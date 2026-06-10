/**
 * web/js/render.js
 * Rendering core for AstraShield Phase 8 Cesium Globe.
 * - Bulk catalog: PointPrimitiveCollection (NEVER individual Entities for 1500)
 * - Hero objects (1-2): Cesium.Entity + Polyline for orbits
 * - Orbits drawn in inertial/ECI frame using computeIcrfToFixedMatrix
 * - Client propagation via satellite.js (batched, offloaded to Web Worker where possible)
 * - Throttled ~10-15 Hz updates
 * - Depth occlusion (Cesium default + globe depth test)
 * - Colorblind-safe palette
 * - Offline base: NaturalEarthII via buildModuleUrl + hard fallback to baseColor
 * - NO Cesium Ion token
 */

(function () {
  'use strict';

  const Astra = window.AstraShield || (window.AstraShield = {});

  // Demo time step const for orbit sampling (client viz). Mirrors config.MS_PER_MINUTE.
  // All positions from satellite.js prop on TLEs loaded from /api/catalog (golden fixture data).
  const MS_PER_MINUTE = 60000;

  let viewer = null;
  let pointCollection = null;
  let pointPrimitives = new Map(); // norad -> PointPrimitive

  // Heroes
  let heroEntities = new Map(); // norad -> Entity
  let heroOrbitPolylines = new Map(); // norad -> { entity, eciSamples: [{x,y,z}, ...] in km }

  let lastUpdateTime = 0;
  const UPDATE_THROTTLE_MS = 70; // ~14 Hz target

  // Colorblind-safe (lazy init to avoid ReferenceError if Cesium not yet loaded - BUG-05 fix)
  let COLORS;
  function initColors() {
    if (COLORS) return;
    COLORS = {
      catalog: Cesium.Color.fromCssColorString('#8fa3b8'),      // muted blue-gray
      heroPrimary: Cesium.Color.fromCssColorString('#d55e00'),  // vermillion
      heroSecondary: Cesium.Color.fromCssColorString('#cc79a7'),// reddish purple
      highRisk: Cesium.Color.fromCssColorString('#e69f00'),     // orange
      postManeuver: Cesium.Color.fromCssColorString('#009e73'), // teal
      selected: Cesium.Color.fromCssColorString('#56b4e9')
    };
  }

  // Web Worker for propagation (offload per design)
  // BUG-08 FIXED (per report Fixed Code): single pendingWorkerResolve + workerRequestId slot
  // replaced by pendingWorkerResolves = new Map() + reqId plumbing (pass/echo/resolve-by-reqId + timeout).
  // Includes worker blob echo of reqId. Prevents race at ~12Hz concurrent propagateBatchViaWorker calls.
  let propWorker = null;
  let workerRequestId = 0;
  const pendingWorkerResolves = new Map();

  function initWorker() {
    if (propWorker) return;
    // Worker code as blob so no extra file.
    // Import from LOCAL BUNDLE (assets/satellite.min.js) - fully static/offline, no CDN.
    // Compute absolute URL here (main thread / page context) before embedding in blob string.
    // Blob worker's importScripts relative would resolve against the blob: URL (not page), so satellite undefined -> [] results -> ZERO sats.
    let relPath = '../assets/satellite.min.js';
    if (location.protocol !== 'file:') {
      relPath = '/assets/satellite.min.js';
    } else {
      const pathLower = location.pathname.toLowerCase();
      if (pathLower.includes('/screens/') || pathLower.includes('/phase_')) {
        relPath = '../../satellite.min.js';
      }
    }
    const satelliteJsAbsoluteUrl = new URL(relPath, location.href).href;
    const workerSrc = `
      importScripts(${JSON.stringify(satelliteJsAbsoluteUrl)});

      // Cache satrecs by norad to avoid re-parsing TLEs on every ~12Hz batch (perf fix per tester)
      self.satrecCache = self.satrecCache || new Map();

      self.onmessage = function(e) {
        const msg = e.data || {};
        if (msg.type === 'loadCatalog') {
          // Parse TLEs ONCE per catalog load, store in cache
          const cat = msg.catalog || [];
          self.satrecCache.clear();
          for (let i = 0; i < cat.length; i++) {
            const item = cat[i];
            if (!item || !item.norad || !item.tle1 || !item.tle2) continue;
            try {
              const rec = satellite.twoline2satrec(item.tle1, item.tle2);
              if (rec && !rec.error) {
                self.satrecCache.set(Number(item.norad), rec);
              }
            } catch (err) {}
          }
          self.postMessage({ type: 'catalogLoaded', count: self.satrecCache.size });
          return;
        }

        if (msg.type !== 'propagate') return;

        const date = new Date(msg.dateISO);
        const norads = msg.norads || [];
        const results = [];

        for (let i = 0; i < norads.length; i++) {
          const norad = norads[i];
          const satrec = self.satrecCache.get(Number(norad));
          if (!satrec) continue;

          try {
            const pv = satellite.propagate(satrec, date);
            if (!pv || !pv.position) continue;

            results.push({
              norad: norad,
              eci: { x: pv.position.x, y: pv.position.y, z: pv.position.z } // km
            });
          } catch (err) {
            // ignore bad
          }
        }
        self.postMessage({ type: 'positions', reqId: msg.reqId, results, dateISO: msg.dateISO });
      };
    `;
    const blob = new Blob([workerSrc], { type: 'application/javascript' });
    const url = URL.createObjectURL(blob);
    propWorker = new Worker(url);
    URL.revokeObjectURL(url);

    propWorker.onmessage = function(e) {
      if (e.data.type === 'positions') {
        const resolve = pendingWorkerResolves.get(e.data.reqId);
        if (resolve) { resolve(e.data); pendingWorkerResolves.delete(e.data.reqId); }
      }
      // catalogLoaded etc. handled elsewhere or fire-and-forget
    };
  }

  async function propagateBatchViaWorker(noradList, date) {
    if (!propWorker) initWorker();
    const reqId = ++workerRequestId;
    return new Promise((resolve) => {
      pendingWorkerResolves.set(reqId, resolve);
      propWorker.postMessage({ type: 'propagate', reqId, norads: noradList, dateISO: date.toISOString() });
      setTimeout(() => {
        if (pendingWorkerResolves.has(reqId)) {
          pendingWorkerResolves.get(reqId)({ type: 'positions', results: [], dateISO: date.toISOString() });
          pendingWorkerResolves.delete(reqId);
        }
      }, 3000);
    });
  }

  // Load catalog TLEs into worker ONCE for satrec caching (called on catalog load)
  function loadCatalogToWorker(catalogItems) {
    if (!propWorker) initWorker();
    const payload = (catalogItems || []).map(item => ({
      norad: Number(item.norad_id || item.norad),
      tle1: (item.tle_line1 || '').trim(),
      tle2: (item.tle_line2 || '').trim()
    })).filter(p => p.norad && p.tle1 && p.tle2);
    propWorker.postMessage({ type: 'loadCatalog', catalog: payload });
  }

  function createViewer() {
    if (viewer) return viewer;

    // Disable Ion completely
    if (Cesium.Ion) {
      Cesium.Ion.defaultAccessToken = '';
    }

    try {
      viewer = new Cesium.Viewer('cesiumContainer', {
        baseLayer: Cesium.ImageryLayer.fromProviderAsync(
          Cesium.TileMapServiceImageryProvider.fromUrl(
            Cesium.buildModuleUrl('Assets/Textures/NaturalEarthII')
          )
        ),
        baseLayerPicker: false,
        geocoder: false,
        homeButton: false,
        infoBox: false,
        sceneModePicker: false,
        selectionIndicator: false,
        timeline: false,
        animation: false,
        navigationHelpButton: false,
        fullscreenButton: false,
        skyBox: new Cesium.SkyBox({
          sources: {
            positiveX: Cesium.buildModuleUrl('Assets/Textures/SkyBox/tycho8_px_80.jpg'),
            negativeX: Cesium.buildModuleUrl('Assets/Textures/SkyBox/tycho8_mx_80.jpg'),
            positiveY: Cesium.buildModuleUrl('Assets/Textures/SkyBox/tycho8_py_80.jpg'),
            negativeY: Cesium.buildModuleUrl('Assets/Textures/SkyBox/tycho8_my_80.jpg'),
            positiveZ: Cesium.buildModuleUrl('Assets/Textures/SkyBox/tycho8_pz_80.jpg'),
            negativeZ: Cesium.buildModuleUrl('Assets/Textures/SkyBox/tycho8_mz_80.jpg')
          }
        })
      });

      // Nice dark space look + colorblind friendly (set EARLY as hard fallback before tile listener per NEW-BUG-46 fix)
      viewer.scene.backgroundColor = Cesium.Color.fromCssColorString('#0a0f1c');
      viewer.scene.globe.baseColor = Cesium.Color.fromCssColorString('#112233'); // set early as fallback

      // Fallback if NaturalEarthII not available (strict offline or asset path) - tilesEverLoaded logic to detect load failure
      let tilesEverLoaded = false;
      viewer.scene.globe.tileLoadProgressEvent.addEventListener((count) => {
        if (count > 0) tilesEverLoaded = true;  // tiles did start loading
        if (count === 0 && !tilesEverLoaded) {
          // Count reached 0 without any tiles ever loading - bundle likely missing
          console.warn('[render] No tiles loaded - NaturalEarthII bundle may be missing. Using baseColor fallback.');
          // baseColor is already set; globe will not appear black
        }
      });

      // Make sure depth test / occlusion works for points behind globe
      viewer.scene.globe.depthTestAgainstTerrain = true;

      // Performance hints
      viewer.scene.fog.enabled = false;
      viewer.scene.highDynamicRange = false;

      console.log('[render] Cesium viewer created (no Ion, offline base attempted)');
    } catch (err) {
      console.error('[render] viewer creation issue, using minimal fallback', err);
      // Ultra-minimal fallback so globe never black
      viewer = new Cesium.Viewer('cesiumContainer', {
        imageryProvider: false,
        baseLayerPicker: false,
        geocoder: false,
        timeline: false,
        animation: false
      });
      viewer.scene.globe.baseColor = Cesium.Color.fromCssColorString('#112233');
    }

    return viewer;
  }

  function initPointCollection() {
    if (pointCollection) return pointCollection;

    pointCollection = viewer.scene.primitives.add(new Cesium.PointPrimitiveCollection({
      blendOption: Cesium.BlendOption.OPAQUE_AND_TRANSLUCENT
    }));
    return pointCollection;
  }

  function ensurePoint(norad, name, initialPos) {
    if (pointPrimitives.has(norad)) return pointPrimitives.get(norad);

    const pt = pointCollection.add({
      position: initialPos || Cesium.Cartesian3.ZERO,
      color: COLORS.catalog,
      pixelSize: 2.2,
      outlineWidth: 0,
      disableDepthTestDistance: 0 // enable depth occlusion by default
    });
    pt.id = norad; // for picking if needed
    pointPrimitives.set(norad, pt);
    return pt;
  }

  function createHeroEntity(norad, name, color) {
    if (heroEntities.has(norad)) return heroEntities.get(norad);

    const entity = viewer.entities.add({
      name: name || ('SAT ' + norad),
      position: Cesium.Cartesian3.ZERO,
      point: {
        pixelSize: 7,
        color: color,
        outlineColor: Cesium.Color.WHITE,
        outlineWidth: 1.5
      },
      label: {
        text: name || String(norad),
        font: '11px sans-serif',
        fillColor: Cesium.Color.WHITE,
        outlineColor: Cesium.Color.BLACK,
        outlineWidth: 2,
        pixelOffset: new Cesium.Cartesian2(0, -18),
        show: true
      },
      path: {
        show: false // we draw our own inertial polylines for full orbit
      }
    });

    heroEntities.set(norad, entity);
    return entity;
  }

  function createHeroOrbitPolyline(norad, color) {
    // The polyline will have its positions updated every frame from ECI samples
    const polylineEntity = viewer.entities.add({
      polyline: {
        positions: new Cesium.CallbackProperty(() => {
          const data = heroOrbitPolylines.get(norad);
          if (!data || !data.ecefPositions || data.ecefPositions.length === 0) return [];
          return data.ecefPositions;
        }, false),
        width: 1.8,
        material: new Cesium.ColorMaterialProperty(color.withAlpha(0.85)),
        depthFailMaterial: new Cesium.ColorMaterialProperty(color.withAlpha(0.3))
      }
    });
    heroOrbitPolylines.set(norad, { entity: polylineEntity, eciSamples: [], ecefPositions: [] });
    return polylineEntity;
  }

  // Ghost for post-maneuver "dodge" visual (red->teal). MUST use identical ECI + CallbackProperty + computeIcrfToFixedMatrix as hero polylines.
  let ghostData = null; // {norad, entity, eciSamples, ecefPositions}

  function createGhostOrbit(norad, dodgeKm = 10) {
    if (!viewer) return;
    const obj = Astra.catalog && Astra.catalog.getObject(norad);
    const satrec = Astra.catalog && Astra.catalog.getSatrec(norad);
    if (!obj || !satrec) return;

    // Remove previous
    if (ghostData && ghostData.entity) {
      try { viewer.entities.remove(ghostData.entity); } catch (_) {}
    }

    const eciSamples = sampleECIOrbit(satrec, new Date(), 80);
    if (eciSamples.length < 3) return;

    // Apply a visual dodge offset to samples for the "predicted" post-burn orbit (illustrative only; real would come from sim)
    const dodge = (dodgeKm || 10) * 0.8;
    const dodgedSamples = eciSamples.map((p, idx) => ({
      x: p.x + dodge * Math.sin(idx / 8),
      y: p.y + dodge * 0.4 * Math.cos(idx / 7),
      z: p.z + dodge * 0.15
    }));

    const color = Cesium.Color.fromCssColorString('#009e73'); // teal post-maneuver

    const polyEntity = viewer.entities.add({
      polyline: {
        positions: new Cesium.CallbackProperty(() => {
          if (!ghostData || !ghostData.ecefPositions || ghostData.ecefPositions.length === 0) return [];
          return ghostData.ecefPositions;
        }, false),
        width: 2.2,
        material: new Cesium.ColorMaterialProperty(color.withAlpha(0.75)),
        depthFailMaterial: new Cesium.ColorMaterialProperty(color.withAlpha(0.25))
      }
    });

    ghostData = { norad: Number(norad), entity: polyEntity, eciSamples: dodgedSamples, ecefPositions: [] };
    return polyEntity;
  }

  function updateGhostInertial(simDate) {
    if (!ghostData || !ghostData.eciSamples || ghostData.eciSamples.length === 0) return;
    let icrfToFixed;
    try {
      icrfToFixed = Cesium.Transforms.computeIcrfToFixedMatrix(Cesium.JulianDate.fromDate(simDate));
    } catch (_) { icrfToFixed = Cesium.Matrix3.IDENTITY; }
    const ecef = [];
    const mat = icrfToFixed || Cesium.Matrix3.IDENTITY;
    for (let i = 0; i < ghostData.eciSamples.length; i++) {
      const p = ghostData.eciSamples[i];
      const eciM = eciKmToCartesian(p);
      const ecefP = Cesium.Matrix3.multiplyByVector(mat, eciM, new Cesium.Cartesian3());
      ecef.push(ecefP);
    }
    ghostData.ecefPositions = ecef;
  }

  // Sample one inertial orbit (ECI) for a satrec — called once per hero
  function sampleECIOrbit(satrec, startDate, samples = 90) {
    const out = [];
    if (!satrec) return out;

    // Approximate period from mean motion (if present)
    const mm = satrec.no || (2 * Math.PI / 90); // fallback ~90min
    const periodMin = (2 * Math.PI) / mm;
    const stepMin = (periodMin * 1.6) / samples; // a bit more than 1 rev

    const base = new Date(startDate);

    for (let i = 0; i < samples; i++) {
      const d = new Date(base.getTime() + i * stepMin * MS_PER_MINUTE);
      try {
        const pv = satellite.propagate(satrec, d);
        if (pv && pv.position) {
          out.push({ x: pv.position.x, y: pv.position.y, z: pv.position.z }); // km ECI
        }
      } catch (_) {}
    }
    return out;
  }

  function eciKmToCartesian(eci) {
    return new Cesium.Cartesian3(eci.x * 1000, eci.y * 1000, eci.z * 1000);
  }

  // Convert ECI samples (km) to current ECEF using the ICRF->Fixed matrix at sim time
  function updateInertialPolyline(norad, simDate) {
    const data = heroOrbitPolylines.get(norad);
    if (!data || !data.eciSamples || data.eciSamples.length === 0) return;

    let icrfToFixed;
    try {
      icrfToFixed = Cesium.Transforms.computeIcrfToFixedMatrix(Cesium.JulianDate.fromDate(simDate));
    } catch (_) {
      icrfToFixed = undefined;
    }

    const ecef = [];
    const mat = icrfToFixed || Cesium.Matrix3.IDENTITY;

    for (let i = 0; i < data.eciSamples.length; i++) {
      const p = data.eciSamples[i];
      const eciM = eciKmToCartesian(p);
      const ecefP = Cesium.Matrix3.multiplyByVector(mat, eciM, new Cesium.Cartesian3());
      ecef.push(ecefP);
    }
    data.ecefPositions = ecef;
  }

  // Main public update — called from main loop at throttled rate
  async function updatePositions(date, noradList, options = {}) {
    if (!viewer || !pointCollection) return;
    const nowMs = Date.now();
    if (nowMs - lastUpdateTime < UPDATE_THROTTLE_MS && !options.force) return;
    lastUpdateTime = nowMs;

    const useWorker = !options.noWorker;
    const validNorads = [];

    noradList.forEach(norad => {
      const obj = Astra.catalog && Astra.catalog.getObject(norad);
      if (obj && obj.tle_line1 && obj.tle_line2) {
        validNorads.push(norad);
      }
    });

    let positions = [];
    if (useWorker && validNorads.length > 0) {
      try {
        const res = await propagateBatchViaWorker(validNorads, date);
        positions = res.results || [];
      } catch (e) {
        positions = [];
      }
    }

    // Fallback or additional: main thread ONLY for tiny sets or worker failure (bulk ~1500 MUST use worker per design; never re-parse on main for full catalog)
    if (positions.length === 0 && validNorads.length < 5) {
      for (let i = 0; i < validNorads.length; i++) {
        const norad = validNorads[i];
        const rec = Astra.catalog && Astra.catalog.getSatrec(norad);
        if (!rec) continue;
        try {
          const pv = satellite.propagate(rec, date);
          if (pv && pv.position) {
            positions.push({ norad, eci: { x: pv.position.x, y: pv.position.y, z: pv.position.z } });
          }
        } catch (_) {}
      }
    }
    // For bulk: if worker returned no positions this frame (transient), keep prior positions in the PointPrimitiveCollection (no main-thread work)

    // Apply to PointPrimitiveCollection (bulk catalog)
    const gmst = satellite.gstime(date);

    positions.forEach(item => {
      const norad = item.norad;
      let pt = pointPrimitives.get(norad);
      if (!pt) {
        // lazy create on first sight
        pt = ensurePoint(norad, '', Cesium.Cartesian3.ZERO);
      }

      try {
        let cart;
        if (item.eci) {
          // convert ECI -> geodetic for fixed-frame point position (current location)
          const gd = satellite.eciToGeodetic(item.eci, gmst);
          const lon = satellite.degreesLong(gd.longitude);
          const lat = satellite.degreesLat(gd.latitude);
          const h = gd.height; // km
          cart = Cesium.Cartesian3.fromDegrees(lon, lat, h * 1000);
        } else if (item.cartesian) {
          cart = item.cartesian;
        }
        if (cart) pt.position = cart;
      } catch (e) {
        // leave previous pos
      }
    });

    // Update hero current positions + inertial orbits
    const julian = Cesium.JulianDate.fromDate(date);
    heroEntities.forEach((entity, norad) => {
      const posItem = positions.find(p => p.norad === norad);
      if (!posItem || !posItem.eci) return;

      try {
        const gd = satellite.eciToGeodetic(posItem.eci, gmst);
        const lon = satellite.degreesLong(gd.longitude);
        const lat = satellite.degreesLat(gd.latitude);
        const h = gd.height;
        const cart = Cesium.Cartesian3.fromDegrees(lon, lat, h * 1000);
        entity.position = cart;  // direct (no if (entity.position) guard; createHeroEntity ensures the property exists)
        if (entity.point) { /* already configured */ }

        // Also keep inertial polyline in sync
        updateInertialPolyline(norad, date);
      } catch (_) {}
    });

    // Update ghost (post-maneuver dodge) using identical inertial logic
    try { updateGhostInertial(date); } catch (_) {}

    // Request render (Cesium will handle)
    if (viewer.scene) viewer.scene.requestRender();
  }

  function setHero(norad, isPrimary = true) {
    const obj = Astra.catalog && Astra.catalog.getObject(norad);
    if (!obj) return;

    const color = isPrimary ? COLORS.heroPrimary : COLORS.heroSecondary;
    const ent = createHeroEntity(norad, obj.name, color);

    // Current position will be driven by updatePositions
    // Create inertial orbit polyline once
    if (!heroOrbitPolylines.has(norad)) {
      createHeroOrbitPolyline(norad, color);

      const rec = Astra.catalog.getSatrec(norad);
      const samples = sampleECIOrbit(rec, new Date(), 110);
      const data = heroOrbitPolylines.get(norad);
      if (data) {
        data.eciSamples = samples;
      }
    }

    // Make point collection point for hero a bit larger / different if exists
    const pt = pointPrimitives.get(norad);
    if (pt) {
      pt.pixelSize = 4.5;
      pt.color = color;
    }

    return ent;
  }

  function highlightRisk(norad, riskLevel /* 'high' | 'low' */) {
    const pt = pointPrimitives.get(norad);
    if (pt) {
      pt.color = (riskLevel === 'high') ? COLORS.highRisk : COLORS.postManeuver;
      pt.pixelSize = (riskLevel === 'high') ? 3.8 : 3.2;
    }
    const ent = heroEntities.get(norad);
    if (ent && ent.point) {
      ent.point.color = (riskLevel === 'high') ? COLORS.highRisk : COLORS.postManeuver;
    }
  }

  function clearHighlights() {
    pointPrimitives.forEach((pt, norad) => {
      const isHero = heroEntities.has(norad);
      pt.color = isHero ? (pt.pixelSize > 4 ? COLORS.heroPrimary : COLORS.heroSecondary) : COLORS.catalog;
      pt.pixelSize = isHero ? 4.5 : 2.2;
    });
  }

  function flyToDemoPath(primaryNorad, secondaryNorad, tcaDate) {
    if (!viewer) return;
    // Scripted camera path for the demo (one-key)
    const center = Astra.catalog && Astra.catalog.getObject(primaryNorad);
    if (!center) return;

    // Fly over the hero pair at roughly TCA
    // Demo camera paths (narrative cinematic for LEO overview + close conjunction view).
    // Coords are UI-only (chosen for Phase 8 demo fly); actual sat data/positions come from golden fixture TLEs via /api + satellite.js.
    // Matches main.js DEMO_* / DEMO_FORCED_NORADS (from config.py DEMO_FORCED_NORADS, SIM_*); not production hardcoded data. See config for fly notes.
    viewer.camera.flyTo({
      destination: Cesium.Cartesian3.fromDegrees(0, 25, 8500000), // good overview of LEO plane
      orientation: {
        heading: Cesium.Math.toRadians(30),
        pitch: Cesium.Math.toRadians(-55),
        roll: 0
      },
      duration: 2.8,
      complete: () => {
        // Second leg: closer look at conjunction
        setTimeout(() => {
          viewer.camera.flyTo({
            destination: Cesium.Cartesian3.fromDegrees(12, 48, 1200000),
            orientation: {
              heading: Cesium.Math.toRadians(12),
              pitch: Cesium.Math.toRadians(-32),
              roll: 0
            },
            duration: 1.9
          });
        }, 800);
      }
    });
  }

  function init() {
    initColors();  // BUG-05 fix: ensure COLORS lazy init after Cesium is guaranteed present
    createViewer();
    initPointCollection();
    initWorker();

    // Initial camera: nice crowded LEO view (demo narrative coord only)
    viewer.camera.setView({
      destination: Cesium.Cartesian3.fromDegrees(-25, 32, 9500000),
      orientation: {
        heading: Cesium.Math.toRadians(40),
        pitch: Cesium.Math.toRadians(-48),
        roll: 0.0
      }
    });

    // Add a few stars / help the feel
    viewer.scene.skyAtmosphere.show = false;

    console.log('[render] initialized PointPrimitiveCollection + hero support');

    // Listen for catalog load (from catalog.js) to push TLEs to worker for one-time satrec caching
    document.addEventListener('astra:catalog-loaded', (ev) => {
      try {
        const items = (Astra.catalog && Astra.catalog.raw) || [];
        if (items.length > 0) {
          loadCatalogToWorker(items);
        }
      } catch (e) {}
    });

    // If catalog already loaded before render.init() (event dispatch in catalog.js precedes
    // the .then() that calls init() + listener attach due to promise timing), push now.
    // Critical: without this, worker satrecCache stays empty, all 'propagate' return [],
    // positions never update from worker (only <5 fallback), sats stay at ZERO.
    // Complements the BUG-24 importScripts absolute URL fix; ensures data reaches the (now-loadable) satellite in worker.
    try {
      const items = (Astra.catalog && Astra.catalog.raw) || [];
      if (items.length > 0) {
        loadCatalogToWorker(items);
      }
    } catch (e) {}

    // Expose for debug + cross-module (e.g. manual load or ghost integration)
    Astra.render = {
      viewer: () => viewer,
      updatePositions,
      setHero,
      highlightRisk,
      clearHighlights,
      flyToDemoPath,
      loadCatalogToWorker,
      createGhostOrbit,  // uses exact ECI/Callback/computeIcrfToFixedMatrix for dodge visual (no smear)
      getPointCount: () => pointPrimitives.size
    };
  }

  Astra.render = Astra.render || {};
  Astra.render.init = init;
  // The rest assigned inside init
})();
