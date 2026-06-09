/**
 * web/js/catalog.js
 * Catalog loader for AstraShield Phase 8.
 * ONLY source of truth: GET /api/catalog (backend reads data/golden/timeline.json exclusively).
 * Parses TLEs with satellite.js into satrecs for client-side propagation.
 * Never hardcodes production NORADs, TLEs, or positions (demo/fixture values from config/fixture; production should externalize via backend).
 */

(function () {
  'use strict';

  const Astra = window.AstraShield || (window.AstraShield = {});

  let rawCatalog = [];           // from /api/catalog
  let satrecs = new Map();       // norad_id (number) -> satrec
  let meta = null;

  async function loadCatalog() {
    const el = document.getElementById('catalog-summary');
    if (el) el.textContent = 'Fetching /api/catalog ...';

    try {
      const res = await fetch('/api/catalog', { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const data = await res.json();

      // Expected: { catalog: [...], meta? } or just array per common backend; be tolerant
      rawCatalog = Array.isArray(data) ? data : (data.catalog || []);
      meta = data.meta || null;

      satrecs.clear();
      let parsed = 0;
      rawCatalog.forEach(item => {
        if (!item.tle_line1 || !item.tle_line2) return;
        try {
          const rec = satellite.twoline2satrec(item.tle_line1.trim(), item.tle_line2.trim());
          if (rec && !rec.error) {
            satrecs.set(Number(item.norad_id), rec);
            parsed++;
          }
        } catch (e) {
          console.warn('[catalog] bad TLE for', item.norad_id, e);
        }
      });

      if (el) el.innerHTML = `Loaded <strong>${rawCatalog.length}</strong> objects<br><small>${parsed} propagatable</small>`;

      const countEl = document.getElementById('catalog-count');
      if (countEl) countEl.textContent = rawCatalog.length;

      console.log('[catalog] loaded', rawCatalog.length, 'objects; satrecs:', satrecs.size);

      // Notify others
      document.dispatchEvent(new CustomEvent('astra:catalog-loaded', { detail: { count: rawCatalog.length, meta } }));
      // Also push to render worker cache immediately (for satrec one-time parse)
      if (Astra.render && Astra.render.loadCatalogToWorker) {
        try { Astra.render.loadCatalogToWorker(rawCatalog); } catch (_) {}
      }
      return { catalog: rawCatalog, satrecs, meta };
    } catch (err) {
      console.error('[catalog] fetch failed — using minimal stub for UI dev (will be replaced by real /api when backend ready)', err);
      // Graceful fallback ONLY for pure frontend dev without server (never in real demo).
      // DEV STUB: intentionally EMPTY array to comply with "demo seeds from golden or API" (no hardcoded production data).
      // (Demo values from config/fixture; production should externalize). Primary path /api/catalog always used when backend present (reads data/golden/timeline.json).
      // Demo data for no-server case comes from main.js seedFromGolden (golden fallback) + events.
      rawCatalog = [];
      satrecs.clear();
      if (el) el.innerHTML = `<span style="color:var(--high-risk)">DEV STUB (no /api)</span> — ${rawCatalog.length} objs`;
      const countEl = document.getElementById('catalog-count');
      if (countEl) countEl.textContent = rawCatalog.length;
      document.dispatchEvent(new CustomEvent('astra:catalog-loaded', { detail: { count: rawCatalog.length, meta: { devStub: true } } }));
      // Also push to render worker cache immediately (for satrec one-time parse)
      if (Astra.render && Astra.render.loadCatalogToWorker) {
        try { Astra.render.loadCatalogToWorker(rawCatalog); } catch (_) {}
      }
      return { catalog: rawCatalog, satrecs, meta: { devStub: true } };
    }
  }

  function getSatrec(noradId) {
    return satrecs.get(Number(noradId));
  }

  function getObject(noradId) {
    return rawCatalog.find(o => Number(o.norad_id) === Number(noradId));
  }

  function getAllNoradIds() {
    return rawCatalog.map(o => Number(o.norad_id));
  }

  function getHeroIdsFromEvents(events) {
    // Derive hero objects from events (primary + secondary of top risk etc.)
    const ids = new Set();
    (events || []).forEach(e => {
      if (e.primary) ids.add(Number(e.primary));
      if (e.secondary) ids.add(Number(e.secondary));
    });
    return Array.from(ids);
  }

  // Public
  Astra.catalog = {
    loadCatalog,
    getSatrec,
    getObject,
    getAllNoradIds,
    getHeroIdsFromEvents,
    get raw() { return rawCatalog; },
    get satrecMap() { return satrecs; }
  };
})();
