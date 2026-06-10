/**
 * web/js/socket.js
 * Socket.IO client for AstraShield Phase 8.
 * Listens ONLY for events defined in architectural-design.md Phase 7:
 *   clock, conjunction_alert, recommendation, sdr_pass, state_summary
 * On reconnect: expects server to emit a state snapshot.
 * NEVER hardcodes production data — all from backend (which reads data/golden/timeline.json).
 * Demo/fallbacks (e.g. mocks) for pure-frontend dev only; production data from config/fixture via backend. Same-origin served by Flask-SocketIO.
 */

(function () {
  'use strict';

  const Astra = window.AstraShield || (window.AstraShield = {});

  let socket = null;
  const listeners = {
    clock: [],
    conjunction_alert: [],
    recommendation: [],
    sdr_pass: [],
    state_summary: []
  };

  let connectRetries = 0;
  function connect() {
    if (typeof io === 'undefined') {
      if (connectRetries < 20) {
        connectRetries++;
        setTimeout(connect, 100);
        return;
      }
      console.warn('[socket] Socket.IO client not loaded (ok for file:// direct open or pre-backend). Using mock emitter.');
      // Provide a mock for standalone testing of frontend against stub timeline
      Astra._mockSocket = true;
      return;
    }

    try {
      socket = io({ transports: ['websocket', 'polling'] });

      socket.on('connect', () => {
        console.log('[socket] connected', socket.id);
        Astra.ui && Astra.ui.setStatus && Astra.ui.setStatus('connected to backend');
      });

      socket.on('disconnect', (reason) => {
        console.log('[socket] disconnected', reason);
        Astra.ui && Astra.ui.setStatus && Astra.ui.setStatus('disconnected — will auto-reconnect');
      });

      socket.on('connect_error', (err) => {
        console.warn('[socket] connect_error (backend may not be running yet)', err.message);
      });

      // Core listeners per design
      socket.on('clock', (payload) => {
        // payload example: { sim_utc: "2026-06-14T11:30:00Z" (server), sim_time_utc (demo/legacy) , speed: 60 }  -- sim times from timeline meta / config.SIM_START_UTC / DEMO_FORCED_NORADS etc (no new hardcodes)
        fire('clock', payload);
      });

      socket.on('conjunction_alert', (event) => {
        // full event object matching timeline.json events + extra viz hints
        fire('conjunction_alert', event);
      });

      socket.on('recommendation', (rec) => {
        fire('recommendation', rec);
      });

      socket.on('sdr_pass', (pass) => {
        fire('sdr_pass', pass);
      });

      // socket.js — state_summary comment parity (BUG-06 follow-up)
      socket.on('state_summary', (summary) => {
        // { meta, num_catalog, num_events, num_recommendations, num_sdr_passes }  -- matches server/timeline.py:get_timeline_summary
        fire('state_summary', summary);
      });

      socket.on('conjunction_snapshot', (events) => {
        if (Array.isArray(events)) {
          events.forEach(evt => fire('conjunction_alert', evt));
        }
      });

      socket.on('recommendation_snapshot', (recs) => {
        if (Array.isArray(recs)) {
          recs.forEach(rec => fire('recommendation', rec));
        }
      });

      socket.on('sdr_pass_snapshot', (passes) => {
        if (Array.isArray(passes)) {
          passes.forEach(pass => fire('sdr_pass', pass));
        }
      });

      // On reconnect the server is expected to push a snapshot via state_summary or individual events
    } catch (e) {
      console.error('[socket] init failed', e);
    }
  }

  function fire(type, data) {
    (listeners[type] || []).forEach(fn => {
      try { fn(data); } catch (err) { console.error('[socket] listener error', type, err); }
    });
    // Also emit a DOM event for loose coupling if needed
    document.dispatchEvent(new CustomEvent('astra:' + type, { detail: data }));
  }

  function on(type, fn) {
    if (!listeners[type]) listeners[type] = [];
    listeners[type].push(fn);
  }

  function off(type, fn) {
    if (!listeners[type]) return;
    listeners[type] = listeners[type].filter(f => f !== fn);
  }

  function emit(type, data) {
    if (socket && socket.connected) {
      socket.emit(type, data);
    } else if (Astra._mockSocket) {
      // For mock dev: echo some things
      console.log('[socket mock] emit', type, data);
    }
  }

  // Public API
  Astra.socket = {
    connect,
    on,
    off,
    emit,
    getSocket: () => socket
  };

  // Auto-connect on load (safe)
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => Astra.socket.connect());
  } else {
    Astra.socket.connect();
  }
})();
