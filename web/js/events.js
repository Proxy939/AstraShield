/**
 * web/js/events.js
 * Conjunction alert + event handling for AstraShield Phase 8.
 * Receives via Socket (conjunction_alert) or initial REST /api/events.
 * Updates UI + delegates to render for hero highlight + color changes.
 * Colorblind-safe + depth occlusion already in render.
 */

(function () {
  'use strict';

  const Astra = window.AstraShield || (window.AstraShield = {});

  // Demo threshold for risk coloring in UI list. Matches config.PC_HIGH_RISK (1e-4).
  // Real Pc values come from /api/events (golden timeline) or socket; this is just UI bucket.
  // (Use PC_HIGH_RISK name to match config.py)
  const PC_HIGH_RISK = 1e-4;
  const DEMO_PC_HIGH_RISK = PC_HIGH_RISK;

  let currentEvents = [];
  let selectedEventId = null;

  function showToast(msg, ms = 3800) {
    const container = document.getElementById('toast-container');
    if (!container) return;
    const div = document.createElement('div');
    div.className = 'alert-toast';
    div.textContent = msg;
    container.appendChild(div);
    setTimeout(() => {
      if (div.parentNode) div.parentNode.removeChild(div);
    }, ms);
  }

  function renderEventList(events) {
    const el = document.getElementById('event-list');
    if (!el) return;
    el.innerHTML = '';
    if (!events || events.length === 0) {
      el.innerHTML = '<div style="color:#9aa7c7;font-size:11px">No active conjunctions.</div>';
      return;
    }
    events.slice(0, 6).forEach(evt => {
      const d = document.createElement('div');
      d.className = 'event-item';
      const risk = (evt.probability_of_collision || 0) > PC_HIGH_RISK ? 'HIGH' : 'MED';
      d.innerHTML = `
        <div><strong>${evt.event_id}</strong> <span class="risk" style="color:${risk==='HIGH'?'#e69f00':'#f0e442'}">${risk}</span></div>
        <div style="font-size:10px;opacity:0.85">${evt.primary} × ${evt.secondary} • ${(evt.miss_distance_km||0).toFixed(2)} km</div>
      `;
      d.onclick = () => selectEvent(evt.event_id, evt);
      el.appendChild(d);
    });
  }

  function selectEvent(eventId, evt) {
    selectedEventId = eventId;
    // Show in why panel via recommendation module if present
    if (Astra.recommendation && Astra.recommendation.showWhyForEvent) {
      Astra.recommendation.showWhyForEvent(evt);
    }
    // Highlight heroes in render
    if (Astra.render && Astra.render.clearHighlights) Astra.render.clearHighlights();
    if (Astra.render && Astra.render.highlightRisk) {
      if (evt.primary) Astra.render.highlightRisk(Number(evt.primary), 'high');
      if (evt.secondary) Astra.render.highlightRisk(Number(evt.secondary), 'high');
    }
    // Optionally fly
    if (Astra.render && Astra.render.viewer) {
      const v = Astra.render.viewer();
      if (v && evt.primary) {
        const obj = Astra.catalog && Astra.catalog.getObject(evt.primary);
        if (obj) {
          // light fly (demo camera coord for event select; narrative only, not from data/fixture; see config.py notes on fly coords)
          v.camera.flyTo({
            destination: Cesium.Cartesian3.fromDegrees(0, 40, 2500000),
            duration: 1.2
          });
        }
      }
    }
  }

  function handleConjunctionAlert(evt) {
    // evt matches schema from timeline + possible extra viz fields
    currentEvents = currentEvents.filter(e => e.event_id !== evt.event_id);
    currentEvents.unshift(evt);
    if (currentEvents.length > 8) currentEvents.pop();

    renderEventList(currentEvents);

    // Prominent toast for the demo narrative
    const pc = evt.probability_of_collision;
    const miss = evt.miss_distance_km;
    const msg = `CONJUNCTION ALERT: ${evt.primary} × ${evt.secondary}  •  Pc=${(pc||0).toExponential(1)}  miss=${miss}km`;
    showToast(msg);

    // Auto select top event
    if (!selectedEventId || evt.rank === 1) {
      selectEvent(evt.event_id, evt);
    }

    // Mark heroes for render
    if (Astra.render) {
      if (evt.primary) Astra.render.setHero && Astra.render.setHero(Number(evt.primary), true);
      if (evt.secondary) Astra.render.setHero && Astra.render.setHero(Number(evt.secondary), false);
      if (Astra.render.highlightRisk) {
        if (evt.primary) Astra.render.highlightRisk(Number(evt.primary), 'high');
      }
    }

    // Update left panel count if needed
    const evEl = document.getElementById('event-list');
    if (evEl) { /* already rendered */ }
  }

  function loadInitialEvents() {
    // Called by main after catalog; fetch /api/events (backend only; design also specifies /api/events/<id>)
    fetch('/api/events', { cache: 'no-store' })
      .then(r => r.ok ? r.json() : Promise.reject())
      .then(data => {
        const list = Array.isArray(data) ? data : (data.events || []);
        currentEvents = list;
        renderEventList(currentEvents);
        // Auto-hero the #1 if present
        const top = list.find(e => e.rank === 1) || list[0];
        if (top && Astra.render) {
          if (top.primary) Astra.render.setHero(Number(top.primary), true);
          if (top.secondary) Astra.render.setHero(Number(top.secondary), false);
          if (Astra.render.highlightRisk && top.primary) Astra.render.highlightRisk(Number(top.primary), 'high');
        }
      })
      .catch(() => {
        // stub handled by catalog + main will inject demo event when socket mock
      });
  }

  // Public
  Astra.events = {
    handleConjunctionAlert,
    loadInitialEvents,
    getCurrentEvents: () => currentEvents,
    selectEvent
  };

  // Listen to socket events (registered in main or automatically via module load order)
  document.addEventListener('astra:conjunction_alert', (e) => {
    if (e.detail) Astra.events.handleConjunctionAlert(e.detail);
  });
})();
