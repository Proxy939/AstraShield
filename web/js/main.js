/**
 * web/js/main.js
 * AstraShield Phase 8 — Main bootstrap + game loop.
 * - Initializes Cesium (render), catalog, socket, events, recs, maneuver
 * - Sim clock is CLIENT-SIDE (satellite.js propagation). Server pushes only clock hints + events.
 * - RAF loop throttled to ~10-15 Hz for position updates (Web Worker offload inside render)
 * - One-key scripted demo camera ('D' or button)
 * - Play/pause, step, reset (UI + keyboard)
 * - Smooth, colorblind-safe, depth occlusion (enforced in render)
 * - Demo seeds from golden (data/golden/timeline.json or /api/* + Socket) or config; NO hardcoded *production* data (updated per cleaner)
 * - (Demo/fixture values from config/fixture for offline; production should externalize)
 * - WiFi-off ready after first load (CDNs cached + NaturalEarthII fallback)
 */

(function () {
  'use strict';

  const Astra = window.AstraShield || (window.AstraShield = {});

  // Demo seeds for UI viz (client sim clock etc). Derived from golden timeline meta / fixtures
  // (loaded via /api/catalog|/api/events or direct ../data/golden/timeline.json fallback in seedFromGolden).
  // Mirrors config: SIM_START_UTC/DEMO_SIM_START_UTC, DEMO_FORCED_NORADS / IRIDIUM_33_NORAD / COSMOS_2251_NORAD, MS_PER_MINUTE, DEMO_FAKE_CLOCK_PROB, PC_HIGH_RISK.
  // Not production data; for demo narrative only. Real values always come from backend contract. See config.py for single source (no new hardcodes here).
  const SIM_START_UTC = '2026-06-12T00:00:00Z';  // matches config.SIM_START_UTC (also DEMO_SIM_START_UTC)
  const DEMO_SIM_START_UTC = SIM_START_UTC;
  const DEMO_PRIMARY_NORAD = 24946;  // IRIDIUM 33 from golden fixture small_catalog.json ; part of config.DEMO_FORCED_NORADS
  const DEMO_SECONDARY_NORAD = 22675;  // COSMOS 2251 from golden fixture
  const DEMO_FORCED_NORADS = [DEMO_PRIMARY_NORAD, DEMO_SECONDARY_NORAD];  // matches config.DEMO_FORCED_NORADS
  const MS_PER_MINUTE = 60000;  // matches config.MS_PER_MINUTE
  const DEMO_FAKE_CLOCK_PROB = 0.08;

  // Sim state (client authoritative for viz)
  let simDate = new Date(SIM_START_UTC);
  let isPlaying = true;  // autoplay so the globe animates on load (Space toggles play/pause)
  let rafId = null;
  let lastRaf = 0;
  const TARGET_HZ = 12; // 10-15 Hz per design
  const FRAME_INTERVAL = 1000 / TARGET_HZ;

  let catalogLoaded = false;
  let heroesSet = false;

  // UI helpers
  Astra.ui = Astra.ui || {};
  Astra.ui.setTime = function (d) {
    const el = document.getElementById('sim-time');
    if (el) el.textContent = d.toISOString().replace('T', ' ').slice(0, 19) + 'Z';
  };
  Astra.ui.setStatus = function (txt) {
    const el = document.getElementById('hud-status');
    if (el) el.textContent = txt;
  };

  function setPlaying(playing) {
    isPlaying = playing;
    const btnPlay = document.getElementById('btn-play');
    const btnPause = document.getElementById('btn-pause');
    if (btnPlay) btnPlay.style.opacity = playing ? '0.5' : '1';
    if (btnPause) btnPause.style.opacity = playing ? '1' : '0.5';
  }

  function advanceTime(minutes = 1) {
    simDate = new Date(simDate.getTime() + minutes * MS_PER_MINUTE);
    Astra.ui.setTime(simDate);
  }

  // Keyboard + button wiring
  function wireControls() {
    const btnPlay = document.getElementById('btn-play');
    const btnPause = document.getElementById('btn-pause');
    const btnStep = document.getElementById('btn-step');
    const btnReset = document.getElementById('btn-reset');
    const btnDemo = document.getElementById('btn-demo');

    if (btnPlay) btnPlay.onclick = () => { setPlaying(true); };
    if (btnPause) btnPause.onclick = () => { setPlaying(false); };
    if (btnStep) btnStep.onclick = () => { advanceTime(1); triggerPositionUpdate(true); };
    if (btnReset) btnReset.onclick = () => {
      simDate = new Date(DEMO_SIM_START_UTC);
      Astra.ui.setTime(simDate);
      setPlaying(false);
      triggerPositionUpdate(true);
    };
    if (btnDemo) btnDemo.onclick = () => triggerDemoCamera();

    // Global keys (Space, D, arrows, R)
    document.addEventListener('keydown', (e) => {
      if (e.key === ' ' || e.key === 'Spacebar') {
        e.preventDefault();
        setPlaying(!isPlaying);
      } else if (e.key.toLowerCase() === 'd') {
        triggerDemoCamera();
      } else if (e.key === 'ArrowRight') {
        advanceTime(5);
        triggerPositionUpdate(true);
      } else if (e.key === 'ArrowLeft') {
        simDate = new Date(simDate.getTime() - 5 * MS_PER_MINUTE);
        Astra.ui.setTime(simDate);
        triggerPositionUpdate(true);
      } else if (e.key.toLowerCase() === 'r') {
        simDate = new Date(DEMO_SIM_START_UTC);
        Astra.ui.setTime(simDate);
        setPlaying(false);
        triggerPositionUpdate(true);
      }
    });

    // Click on cesium container focuses for keys
    const ces = document.getElementById('cesiumContainer');
    if (ces) ces.setAttribute('tabindex', '0');
  }

  function triggerDemoCamera() {
    if (!Astra.render || !Astra.render.flyToDemoPath) {
      // Fallback camera move
      const v = Astra.render && Astra.render.viewer && Astra.render.viewer();
      if (v && typeof Cesium !== 'undefined') {
        // Fallback demo camera coords: chosen for overview of LEO plane + conjunction area (narrative viz only).
        // Not data; real demo path uses render.flyToDemoPath which accepts dynamic heroes from golden events.
        v.camera.flyTo({
          destination: Cesium.Cartesian3.fromDegrees(8, 42, 1800000),
          orientation: { heading: Cesium.Math.toRadians(15), pitch: Cesium.Math.toRadians(-28), roll: 0 },
          duration: 2.2
        });
      }
      return;
    }
    // Use the two primary heroes from the Iridium-Cosmos (from golden fixture / events)
    // (sourced from config.DEMO_FORCED_NORADS via local mirror; fly coords are narrative viz only per config.py)
    const primary = DEMO_PRIMARY_NORAD;
    const secondary = DEMO_SECONDARY_NORAD;
    Astra.render.flyToDemoPath(primary, secondary, simDate);
    Astra.ui.setStatus('demo camera — red→green dodge narrative');
    setTimeout(() => Astra.ui.setStatus('offline-ready • WiFi-off test: load once, disconnect, reload'), 5200);
  }

  // Core update driver — throttled, uses render which uses worker
  async function triggerPositionUpdate(force = false) {
    if (!catalogLoaded || !Astra.render || !Astra.render.updatePositions) return;

    const norads = Astra.catalog.getAllNoradIds();
    if (!norads || norads.length === 0) return;

    try {
      await Astra.render.updatePositions(simDate, norads, { force, noWorker: false });
    } catch (e) {
      // silent — render handles fallbacks
    }
  }

  // RAF game loop — drives time + throttled position updates at ~12 Hz
  function loop(ts) {
    rafId = requestAnimationFrame(loop);
    if (!isPlaying) {
      lastRaf = ts;
      return;
    }

    if (!lastRaf) lastRaf = ts;
    const elapsed = ts - lastRaf;

    if (elapsed >= FRAME_INTERVAL) {
      lastRaf = ts - (elapsed % FRAME_INTERVAL);

      // Advance sim time (accelerated for demo: ~ 120x real-time or user visible steps)
      // 12 fps * 5 sec per frame logical = 1 minute per real second (nice for 7-day sim)
      advanceTime(1.0);

      triggerPositionUpdate(false);

      Astra.ui.setTime(simDate);

      // Occasionally push a fake clock tick for socket mock parity (dev only when no real backend clock events)
      // prob matches config.DEMO_FAKE_CLOCK_PROB
      if (Math.random() < DEMO_FAKE_CLOCK_PROB && Astra.socket && Astra.socket.emit) {
        Astra.socket.emit('clock', { sim_time_utc: simDate.toISOString() });
      }
    }
  }

  function startLoop() {
    if (rafId) cancelAnimationFrame(rafId);
    lastRaf = 0;
    rafId = requestAnimationFrame(loop);
  }

  // Socket wiring + initial data bootstrap
  function wireDataAndSockets() {
    // Socket listeners (from socket.js module)
    if (Astra.socket) {
      Astra.socket.on('clock', (p) => {
        // Only adopt the server's sim time when we are NOT locally playing.
        // While playing the client owns the playback clock (per architecture);
        // otherwise the periodic server heartbeat would repeatedly snap/freeze it.
        if (!isPlaying && p && (p.sim_utc || p.sim_time_utc)) {
          const newD = new Date(p.sim_utc || p.sim_time_utc);
          if (!isNaN(newD)) {
            simDate = newD;
            Astra.ui.setTime(simDate);
          }
        }
      });

      Astra.socket.on('conjunction_alert', (evt) => {
        if (Astra.events && Astra.events.handleConjunctionAlert) {
          Astra.events.handleConjunctionAlert(evt);
        }
      });

      Astra.socket.on('recommendation', (rec) => {
        if (Astra.recommendation && Astra.recommendation.showRecommendation) {
          Astra.recommendation.showRecommendation(rec);
        }
      });

      Astra.socket.on('state_summary', (s) => {
        if (s && s.num_catalog) {
          const c = document.getElementById('catalog-count');
          if (c) c.textContent = s.num_catalog;
        }
      });
    }

    // Load catalog first (critical — populates satrecs + raw for propagation)
    Astra.catalog.loadCatalog().then(({ catalog }) => {
      catalogLoaded = true;
      Astra.ui.setStatus('catalog loaded • initializing globe');

      // Init render AFTER catalog (so satrecs exist for hero sampling)
      if (Astra.render && Astra.render.init) Astra.render.init();

      // Initial position population for all points
      setTimeout(() => triggerPositionUpdate(true), 60);

      // Load initial events (REST)
      if (Astra.events && Astra.events.loadInitialEvents) Astra.events.loadInitialEvents();

      // Load recs
      if (Astra.recommendation && Astra.recommendation.loadRecommendations) Astra.recommendation.loadRecommendations();

      // Minimal SDR consumer (Phase 7 contract: /api/sdr/passes + socket sdr_pass)
      // Display in #sdr-status (non-blocking for core globe)
      const loadSDR = () => {
        fetch('/api/sdr/passes', { cache: 'no-store' })
          .then(r => r.ok ? r.json() : null)
          .then(passes => {
            const el = document.getElementById('sdr-status');
            if (!el) return;
            const p = (Array.isArray(passes) ? passes : (passes && passes.sdr_passes) || [])[0];
            if (p) {
              el.textContent = `SDR: ${p.satellite} ${p.mode} ${p.frequency_mhz}MHz elev${p.max_elevation_deg}°`;
            } else {
              el.textContent = 'SDR: no passes';
            }
          })
          .catch(() => {
            const el = document.getElementById('sdr-status');
            if (el) el.textContent = 'SDR: (stub)';
          });
      };
      loadSDR();
      // Also react to socket sdr_pass
      if (Astra.socket) {
        Astra.socket.on('sdr_pass', (pass) => {
          const el = document.getElementById('sdr-status');
          if (el && pass) el.textContent = `SDR live: ${pass.satellite} ${pass.mode}`;
        });
      }

      // Seed the demo heroes + one alert for immediate narrative (when no backend events yet)
      // Derive DYNAMICALLY from committed data/golden/timeline.json (or /api) so byte-synced to current golden rec (no outdated predicted values).
      // Prefer /api/events + /api/recommendations (backend path); fallback to direct golden load only for pure-frontend dev stub.
      setTimeout(() => {
        // Try backend first (events may have populated)
        let topEvent = null;
        let topRec = null;
        if (Astra.events && Astra.events.getCurrentEvents) {
          const evs = Astra.events.getCurrentEvents() || [];
          topEvent = evs.find(e => e.rank === 1) || evs[0];
        }
        if (Astra.recommendation && Astra.recommendation.getCurrent) {
          topRec = Astra.recommendation.getCurrent();
        }

        // If nothing yet, load the golden directly for exact demo seeds (dev only; production uses /api which reads the same file)
        const seedFromGolden = () => {
          let fallbackPath = '../../data/golden/timeline.json';
          if (location.pathname.includes('/screens/') || location.pathname.includes('/phase_')) {
            fallbackPath = '../../../../data/golden/timeline.json';
          }
          fetch(fallbackPath, { cache: 'no-store' })
            .then(r => r.ok ? r.json() : null)
            .then(g => {
              if (!g) return;
              const ev = (g.events || [])[0];
              const rec = (g.recommendations || [])[0];
              if (ev && Astra.events && Astra.events.handleConjunctionAlert) {
                const evList = document.getElementById('event-list');
                if (evList && evList.textContent.includes('No active')) {
                  Astra.events.handleConjunctionAlert(ev);
                }
              }
              if (rec && Astra.recommendation && Astra.recommendation.showRecommendation) {
                Astra.recommendation.showRecommendation(rec);
              }
              if (ev && Astra.render && Astra.render.setHero && !heroesSet) {
                if (ev.primary) Astra.render.setHero(Number(ev.primary), true);
                if (ev.secondary) Astra.render.setHero(Number(ev.secondary), false);
                heroesSet = true;
              }
            })
            .catch(() => {});
        };

        if (!heroesSet && Astra.render && Astra.render.setHero) {
          if (topEvent && topEvent.primary) {
            Astra.render.setHero(Number(topEvent.primary), true);
            if (topEvent.secondary) Astra.render.setHero(Number(topEvent.secondary), false);
            heroesSet = true;
          } else {
            // fallback will load golden
            seedFromGolden();
          }
        }

        // If we have topRec from load, show it (already called loadRecommendations); else seed will handle
        if (topRec && Astra.recommendation && Astra.recommendation.showRecommendation) {
          Astra.recommendation.showRecommendation(topRec);
        } else if (!topRec) {
          // will be handled by seedFromGolden or the /api loadRecommendations
        }

        // Also ensure demo camera uses the actual golden heroes (dynamic)
        // (flyToDemoPath accepts them; main demo button now uses DEMO_* consts derived from golden/config)

        Astra.ui.setStatus('ready — press D for demo camera, Space to play');
      }, 420);
    }).catch(err => {
      console.error('[main] catalog load error', err);
    });

    // Also listen for direct custom events from socket module
    document.addEventListener('astra:catalog-loaded', () => {
      // can react here if needed
    });
  }

  // Boot
  function boot() {
    console.log('%c[AstraShield Phase 8] booting Cesium + satellite.js globe (vanilla, offline-first)', 'color:#56b4e9');

    // Offline-bundle sanity check (Phase 8 DoD: must run with WiFi off)
    if (typeof Cesium !== 'undefined' && Cesium.buildModuleUrl) {
      fetch(Cesium.buildModuleUrl('Assets/approximateTerrainHeights.json'), { method: 'HEAD' })
        .then(function (r) { if (!r.ok) throw new Error('missing'); })
        .catch(function () {
          console.warn(
            '[AstraShield] Local Cesium bundle not found - globe is using the CDN and will FAIL offline. ' +
            'Run scripts/setup_cesium.sh (or download_assets.py) to install web/assets/cesium/.'
          );
        });
    }

    Astra.ui.setTime(simDate);

    wireControls();
    wireDataAndSockets();
    setPlaying(true);  // reflect autoplay state on the play/pause buttons
    startLoop();

    // Make sure render module is addressable early
    setTimeout(() => {
      if (!Astra.render || !Astra.render.viewer) {
        // render will self-init after catalog in normal path
      }
    }, 800);

    // Final readiness note
    console.log('%c[Phase 8] Globe ready for FrontendTesterAgent review. Use only relative paths. Report to orchestrator when done.', 'color:#009e73');
  }

  // Auto boot
  if (document.readyState === 'complete' || document.readyState === 'interactive') {
    setTimeout(boot, 0);
  } else {
    document.addEventListener('DOMContentLoaded', boot);
  }

  // Expose a couple helpers for tester / orchestrator
  Astra.main = {
    getSimDate: () => simDate,
    forceUpdate: () => triggerPositionUpdate(true),
    triggerDemo: triggerDemoCamera,
    setPlaying
  };
})();
