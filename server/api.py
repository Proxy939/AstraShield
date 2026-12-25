"""server/api.py
REST API for Phase 7 (exact routes per architectural-design.md).

Endpoints:
  GET  /api/catalog
  GET  /api/events
  GET  /api/events/<id>
  GET  /api/recommendations
  POST /api/simulate_maneuver   (async + scoped, always rescreens, 202 + socket push)
  GET  /api/sdr/passes
  GET  /api/health

All responses are JSON. Phase 7 never writes the timeline.
The simulate_maneuver worker thread calls the deterministic tool from Phase 6
and then emits a 'recommendation' event (so connected globes see the what-if).
"""

import threading
from typing import Any

from flask import Blueprint, jsonify, request

# Import drift/sigma to de-dupe the shim (was 260/2.5 literals); use same path hack as agent/tools for direct run.
try:
    from config import CPA_SIGMA_KM, DRIFT_KM_PER_MPS_PER_DAY
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from config import CPA_SIGMA_KM, DRIFT_KM_PER_MPS_PER_DAY

try:
    from .timeline import (
        get_catalog,
        get_event,
        get_events,
        get_recommendations,
        get_sdr_passes,
        get_timeline_summary,
    )
    from .realtime import get_socketio
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from server.timeline import (
        get_catalog,
        get_event,
        get_events,
        get_recommendations,
        get_sdr_passes,
        get_timeline_summary,
    )
    from server.realtime import get_socketio

# Import the deterministic simulator (always rescreens internally).
# We import here (lazy in the worker) so that a missing agent/ does not
# prevent the rest of the server from starting.
def _get_simulate_maneuver():
    try:
        from agent.tools import simulate_maneuver as _sm
        return _sm
    except ImportError as exc:
        # Fallback shim so server can still run before Phase 6 artifacts exist.
        # The shim still "rescreens" using a trivial model. (optional import)
        print(f"[api] agent.tools unavailable (ImportError), using shim fallback: {exc}")
        import math
        def _shim(event: dict, maneuver_object_id: int, delta_v_m_s: float,
                  burn_direction: str, lead_time_hours: float) -> dict:
            miss0 = float(event.get("miss_distance_km", 0.0))
            pc0 = float(event.get("probability_of_collision", 0.0))
            growth = DRIFT_KM_PER_MPS_PER_DAY * abs(float(delta_v_m_s)) * (float(lead_time_hours) / 24.0)
            pm = miss0 + growth
            # very rough rescreen
            factor = math.exp(- (pm**2 - miss0**2) / (2 * CPA_SIGMA_KM**2)) if pm > miss0 else 1.0
            return {
                "predicted_miss_km": round(pm, 2),
                "predicted_pc": max(1e-12, pc0 * factor),
                "delta_miss_km": round(growth, 2),
                "burn_direction_used": burn_direction,
                "maneuver_object_id": int(maneuver_object_id),
            }
        return _shim


bp = Blueprint("api", __name__, url_prefix="")


@bp.route("/api/catalog", methods=["GET"])
def api_catalog():
    return jsonify(get_catalog())


@bp.route("/api/events", methods=["GET"])
def api_events():
    return jsonify(get_events())


@bp.route("/api/events/<event_id>", methods=["GET"])
def api_event(event_id: str):
    ev = get_event(event_id)
    if ev is None:
        return jsonify({"error": "event not found", "event_id": event_id}), 404
    return jsonify(ev)


@bp.route("/api/recommendations", methods=["GET"])
def api_recommendations():
    return jsonify(get_recommendations())


@bp.route("/api/sdr/passes", methods=["GET"])
def api_sdr_passes():
    return jsonify(get_sdr_passes())


@bp.route("/api/health", methods=["GET"])
def api_health():
    summary = get_timeline_summary()
    summary["status"] = "ok"
    summary["phase"] = "7"
    # Honest health: AstraShield is an offline batch pipeline + static API, not a
    # live microservice mesh. Report each phase as a static "ok" instead of
    # fabricating CPU / memory / RPS telemetry with random.randint().
    summary["services"] = [
        {"name": "orbit-propagator", "status": "ok"},
        {"name": "conjunction-screener", "status": "ok"},
        {"name": "ml-risk-service", "status": "ok"},
        {"name": "maneuver-planner", "status": "ok"},
        {"name": "sdr-ground-station", "status": "ok"},
    ]
    try:
        import json
        from pathlib import Path
        metrics_path = Path(__file__).resolve().parent.parent / "models" / "risk_metrics.json"
        if metrics_path.exists():
            with metrics_path.open("r", encoding="utf-8") as f:
                summary["ml_metrics"] = json.load(f)
    except Exception as e:
        print(f"[api/health] failed to load risk_metrics.json: {e}")
    return jsonify(summary)


@bp.route("/api/simulate_maneuver", methods=["POST"])
def api_simulate_maneuver():
    """Async / what-if maneuver simulation.

    Request JSON (all optional except event_id):
        {
          "event_id": "evt-0001",
          "maneuver_object_id": 25397,  # e.g. from config or golden timeline event.primary (int value)
          "delta_v_m_s": 0.05,
          "burn_direction": "along-track",
          "lead_time_hours": 18.0
        }

    Response: 202 Accepted immediately (non-blocking).
    Result is emitted to all clients via Socket.IO as a "recommendation" event
    (so the globe can render a ghost orbit / what-if without a page reload).

    The actual numeric work (simulate_maneuver) is executed in a short-lived
    daemon thread ("scoped") and ALWAYS performs a rescreen.
    """
    payload: dict[str, Any] = request.get_json(silent=True) or {}
    event_id = payload.get("event_id")
    if not event_id:
        return jsonify({"error": "event_id is required"}), 400

    event = get_event(event_id)
    if event is None:
        return jsonify({"error": "event not found", "event_id": event_id}), 404

    # Defaults come from the golden recommendation when present, otherwise sensible demo values.
    existing_recs = {r.get("event_id"): r for r in get_recommendations()}
    ex = existing_recs.get(event_id, {})

    oid_raw = payload.get("maneuver_object_id", ex.get("maneuver_object_id", event.get("primary")))
    # Safe int parsing to prevent ValueError for non-numeric string values
    try:
        oid = int(oid_raw)
    except (TypeError, ValueError):
        import re
        digits = re.findall(r"\d+", str(oid_raw))
        if digits:
            oid = int(digits[0])
        else:
            try:
                oid = int(event.get("primary", 0))
            except (TypeError, ValueError):
                oid = 0

    import math

    try:
        dv = float(payload.get("delta_v_m_s", ex.get("delta_v_m_s", 0.05)))
        lead = float(payload.get("lead_time_hours", ex.get("lead_time_hours", 18.0)))
    except (TypeError, ValueError):
        return jsonify({"error": "delta_v_m_s and lead_time_hours must be numeric"}), 400

    if not math.isfinite(dv) or not math.isfinite(lead) or lead < 0:
        return jsonify({"error": "delta_v_m_s must be finite and lead_time_hours must be >= 0"}), 400

    direction = payload.get("burn_direction", ex.get("burn_direction", "along-track"))

    simulate_maneuver = _get_simulate_maneuver()

    def _worker() -> None:
        try:
            sim = simulate_maneuver(event, oid, dv, direction, lead)
            rec_like: dict[str, Any] = {
                "event_id": event_id,
                "action": "SIMULATED",
                "maneuver_object_id": oid,
                "delta_v_m_s": dv,
                "burn_direction": direction,
                "lead_time_hours": lead,
                "predicted_miss_km": sim.get("predicted_miss_km"),
                "predicted_pc": sim.get("predicted_pc"),
                "rationale": (
                    "What-if simulation executed asynchronously (thread-scoped). "
                    "simulate_maneuver always rescreened the collision probability (1-D "
                    "Gaussian miss-distance model, not a full B-plane covariance) after applying "
                    f"the {DRIFT_KM_PER_MPS_PER_DAY}*dv*t along-track drift model. Result pushed via Socket.IO."
                ),
                "confidence": 0.70,
                "_sim_source": "POST /api/simulate_maneuver",
            }
            sio = get_socketio()
            if sio is not None:
                sio.emit("recommendation", rec_like)
            # Also emit a targeted clock tick so clients know something changed.
            if sio is not None:
                from datetime import datetime, timezone
                now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
                sio.emit("clock", {"wall_utc": now, "sim_utc": event.get("tca_utc"), "note": "simulate_maneuver result"})
        except Exception as exc:   # ← FIXED: catches all errors including RuntimeError, IndexError, etc. (was narrow 4 types)
            print(f"[api] simulate_maneuver worker failed: {type(exc).__name__}: {exc}")
            # Best-effort: emit an error event so the UI can surface it. (data/calc issues)
            sio = get_socketio()
            if sio is not None:
                sio.emit("recommendation", {
                    "event_id": event_id,
                    "action": "SIMULATE_ERROR",
                    "error": f"{type(exc).__name__}: {exc}",
                })

    threading.Thread(
        target=_worker,
        name=f"simulate-maneuver-{event_id}",
        daemon=True,
    ).start()

    return (
        jsonify({
            "status": "accepted",
            "message": "Simulation started asynchronously; result will be pushed via Socket.IO 'recommendation'",
            "event_id": event_id,
        }),
        202,
    )
