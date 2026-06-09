/**
 * web/js/recommendation.js
 * SHAP "why" panel + recommendation display.
 * Data arrives exclusively via Socket 'recommendation' or /api/recommendations.
 * Renders colorblind-safe horizontal bars for SHAP values (miss_distance, rel_velocity, object_size etc).
 * No production data hard-coded (demo values from config/fixture; production should externalize).
 */

(function () {
  'use strict';

  const Astra = window.AstraShield || (window.AstraShield = {});

  let currentRec = null;

  function renderSHAP(shap, container) {
    if (!container) return;
    container.innerHTML = '';

    if (!shap || typeof shap !== 'object') {
      container.innerHTML = '<div style="font-size:11px;color:#9aa7c7">No SHAP attributions for this event.</div>';
      return;
    }

    Object.keys(shap).forEach(key => {
      const val = shap[key];
      const abs = Math.abs(val);
      const pct = Math.min(100, Math.max(4, abs * 220)); // scale for demo (values ~0.1-0.5)

      const row = document.createElement('div');
      row.className = 'shap-label';
      row.innerHTML = `<span>${key}</span><span>${val.toFixed(2)}</span>`;

      const bar = document.createElement('div');
      bar.className = `shap-bar ${val >= 0 ? 'positive' : 'negative'}`;
      bar.style.width = '100%';
      const fill = document.createElement('div');
      fill.className = 'fill';
      fill.style.width = pct + '%';
      bar.appendChild(fill);

      const wrap = document.createElement('div');
      wrap.appendChild(row);
      wrap.appendChild(bar);
      container.appendChild(wrap);
    });
  }

  function showRecommendation(rec) {
    currentRec = rec;
    const content = document.getElementById('maneuver-content');
    if (!content) return;

    if (!rec) {
      content.innerHTML = '<div>No recommendation yet.</div>';
      const btn = document.getElementById('btn-simulate-maneuver');
      if (btn) btn.disabled = true;
      return;
    }

    const html = `
      <div><strong>Event:</strong> ${rec.event_id || '—'}</div>
      <div><strong>Action:</strong> <span style="color:#e69f00;font-weight:600">${rec.action || 'MONITOR'}</span></div>
      <div><strong>Object:</strong> ${rec.maneuver_object_id || '—'}</div>
      <div class="delta-v">Δv = ${(rec.delta_v_m_s || 0).toFixed(3)} m/s  ${rec.burn_direction || ''}</div>
      <div style="margin:4px 0;font-size:11px">Lead time: ${(rec.lead_time_hours || 0).toFixed(1)} h</div>
      <div style="font-size:11px">Predicted miss: ${(rec.predicted_miss_km || 0).toFixed(1)} km &nbsp; Pc: ${(rec.predicted_pc || 0).toExponential(1)}</div>
      <div style="margin-top:4px;font-size:11px;opacity:0.9">${rec.rationale || ''}</div>
      <div style="margin-top:3px;font-size:10px;color:#9aa7c7">Confidence: ${((rec.confidence || 0)*100).toFixed(0)}%</div>
    `;
    content.innerHTML = html;

    const btn = document.getElementById('btn-simulate-maneuver');
    if (btn) {
      btn.disabled = false;
      btn.onclick = () => {
        if (Astra.maneuver && Astra.maneuver.simulate) Astra.maneuver.simulate(rec);
      };
    }

    // If shap is embedded on the rec or we have linked event
    if (rec.shap) {
      const why = document.getElementById('shap-details');
      if (why) renderSHAP(rec.shap, why);
    }

    // Final Verification Phase fix: when a simulated recommendation arrives via socket
    // (backend api.py emits with _sim_source after async simulate_maneuver), trigger the
    // visual dodge (low highlight + ghost orbit) on the maneuver object.
    // This completes the integration matrix for POST /api/simulate_maneuver (202) + socket push.
    if (rec && rec._sim_source === 'POST /api/simulate_maneuver' && Astra.render) {
      const objId = Number(rec.maneuver_object_id);
      if (Astra.render.highlightRisk) {
        Astra.render.highlightRisk(objId, 'low');
      }
      if (Astra.render.createGhostOrbit) {
        const dodgeKm = Number(rec.predicted_miss_km) || 10;   // ← FIXED: extract number
        try {
            Astra.render.createGhostOrbit(objId, dodgeKm);     // ← FIXED: pass number
        } catch (e) { /* render handles */ }
      }
    }
  }

  function showWhyForEvent(evt) {
    const whyContainer = document.getElementById('shap-details');
    if (!whyContainer) return;
    if (evt && evt.shap) {
      renderSHAP(evt.shap, whyContainer);
    } else {
      whyContainer.innerHTML = '<div style="font-size:10px">Event has no SHAP (fetching /api/events/&lt;id&gt;...)</div>';
      // Could fetch /api/events/${evt.event_id} here if needed
    }
  }

  function loadRecommendations() {
    fetch('/api/recommendations', { cache: 'no-store' })
      .then(r => r.ok ? r.json() : [])
      .then(list => {
        if (Array.isArray(list) && list.length) {
          showRecommendation(list[0]);
        }
      })
      .catch(() => { /* stub ok */ });
  }

  // Public
  Astra.recommendation = {
    showRecommendation,
    showWhyForEvent,
    loadRecommendations,
    getCurrent: () => currentRec
  };

  // Socket wiring (listened via custom events too)
  document.addEventListener('astra:recommendation', (e) => {
    if (e.detail) Astra.recommendation.showRecommendation(e.detail);
  });
})();
