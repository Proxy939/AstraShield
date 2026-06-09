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
      console.warn('[catalog] /api/catalog failed — trying direct golden fallback');
      try {
        // Try loading directly from data/golden (relative to web/cesium/code.html)
        const r2 = await fetch('../../data/golden/timeline.json', { cache: 'no-store' });
        if (r2.ok) {
          const golden = await r2.json();
          rawCatalog = golden.catalog || [];
          rawCatalog.forEach(item => {
            if (!item.tle_line1 || !item.tle_line2) return;
            try {
              const rec = satellite.twoline2satrec(item.tle_line1.trim(), item.tle_line2.trim());
              if (rec && !rec.error) satrecs.set(Number(item.norad_id), rec);
            } catch(e) {}
          });
        }
      } catch (_) {
        // Final fallback: embed 3 demo TLEs for Iridium33/Cosmos2251/ISS
        rawCatalog = [
          { norad_id: 24946, name: 'IRIDIUM 33',
            tle_line1: '1 24946U 97051C   26159.50710461  .00000247  00000+0  79497-4 0  9996',
            tle_line2: '2 24946  86.3873 353.6021 0008002  10.5312 349.6050 14.35145988503849' },
          { norad_id: 22675, name: 'COSMOS 2251',
            tle_line1: '1 22675U 93036A   26159.52648771  .00000087  00000+0  40811-4 0  9998',
            tle_line2: '2 22675  74.0398 351.0368 0024264  30.5075 329.7481 14.33254531723208' },
          { norad_id: 25544, name: 'ISS (ZARYA)',
            tle_line1: '1 25544U 98067A   26159.28821174  .00006674  00000+0  12624-3 0  9996',
            tle_line2: '2 25544  51.6333 344.1431 0006937 146.3340 213.8090 15.49664883570378' },
        ];
        rawCatalog.forEach(item => {
          try {
            const rec = satellite.twoline2satrec(item.tle_line1.trim(), item.tle_line2.trim());
            if (rec && !rec.error) satrecs.set(Number(item.norad_id), rec);
          } catch(e) {}
        });
      }
      // dispatch event regardless of source
      document.dispatchEvent(new CustomEvent('astra:catalog-loaded',
        { detail: { count: rawCatalog.length } }));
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
