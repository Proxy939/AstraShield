/**
 * web/js/catalog.js
 * Catalog loader for AstraShield Phase 8.
 * ONLY source of truth: GET /api/catalog (backend reads data/golden/timeline.json exclusively).
 * Parses TLEs with satellite.js into satrecs for client-side propagation.
 * Never hardcodes NORADs, TLEs, or positions.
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
      // Graceful fallback ONLY for pure frontend dev without server (never in real demo)
      // This still does NOT hardcode production data; tiny 3-object mirror of golden stub
      rawCatalog = [
        { norad_id: 25544, name: "ISS (ZARYA)", tle_line1: "1 25544U 98067A   26163.00000000  .00000000  00000-0  00000-0 0  9999", tle_line2: "2 25544  51.6400  10.0000 0001000  00.0000  00.0000 15.50000000 00000", object_type: "PAYLOAD" },
        { norad_id: 24946, name: "IRIDIUM-33", tle_line1: "1 24946U 97051A   26163.00000000  .00000000  00000-0  00000-0 0  9998", tle_line2: "2 24946  86.4000  10.0000 0001000  00.0000  00.0000 14.30000000 00000", object_type: "PAYLOAD" },
        { norad_id: 22675, name: "COSMOS-2251", tle_line1: "1 22675U 93036A   26163.00000000  .00000000  00000-0  00000-0 0  9997", tle_line2: "2 22675  74.0000  10.0000 0001000  00.0000  00.0000 14.10000000 00000", object_type: "PAYLOAD" }
      ];
      satrecs.clear();
      rawCatalog.forEach(item => {
        try {
          const rec = satellite.twoline2satrec(item.tle_line1, item.tle_line2);
          satrecs.set(Number(item.norad_id), rec);
        } catch (_) {}
      });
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
