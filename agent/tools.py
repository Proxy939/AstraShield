"""agent/tools.py
Deterministic numerical tools for the Agentic Maneuver Planner (Phase 6).
All functions are pure, offline, reproducible. No LLM, no network, no side effects.
Hybrid: these compute the numbers; planner + trace supply narration.

Key rules from architectural-design.md:
- Always rescreen after simulated burn (a burn can create new conjunctions).
- Optimize Pc (Gaussian miss-distance model), not raw distance.
- Use along-track rule-of-thumb: ~DRIFT_KM_PER_MPS_PER_DAY km/day separation growth per 1 m/s Δv (see config)
  (equivalent to doc's "≈2.6 km/day per 1 cm/s").
- CARA red line = PC_HIGH_RISK from config.
"""

import math

try:
    from config import CPA_SIGMA_KM, DRIFT_KM_PER_MPS_PER_DAY, PC_HIGH_RISK, IRIDIUM_33_NORAD
except ImportError:
    # Fallback so the module runs when executed directly (python agent/tools.py)
    # or under test harnesses. When run as `python -m agent` the parent path
    # is already on sys.path.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from config import CPA_SIGMA_KM, DRIFT_KM_PER_MPS_PER_DAY, PC_HIGH_RISK, IRIDIUM_33_NORAD


def predict_new_pc(
    pc0: float, miss0_km: float, miss1_km: float, sigma_km: float = CPA_SIGMA_KM
) -> float:
    """Gaussian miss-distance Pc estimator (1-D Gaussian on miss distance; not a true B-plane/covariance computation).

    Used by rescreen and simulate_maneuver. Produces the predicted_pc values
    that go into timeline.json recommendations and the POST /api/simulate_maneuver
    responses.
    """
    if miss1_km <= 0.0:
        return 1.0
    if miss1_km <= miss0_km:
        return float(pc0)
    delta_sq = miss1_km**2 - miss0_km**2
    factor = math.exp(-delta_sq / (2.0 * sigma_km * sigma_km))
    pred = float(pc0) * factor
    return max(1e-12, pred)


def rescreen(event: dict, new_miss_km: float) -> float:
    """Re-estimate probability of collision for a (simulated) new miss distance.

    MANDATORY post-maneuver step. Called by simulate_maneuver and also
    exposed for direct use / testing.
    """
    pc0 = float(event.get("probability_of_collision", 0.0))
    miss0 = float(event.get("miss_distance_km", 0.0))
    return predict_new_pc(pc0, miss0, float(new_miss_km))


def simulate_maneuver(
    event: dict,
    maneuver_object_id: int,
    delta_v_m_s: float,
    burn_direction: str,
    lead_time_hours: float,
) -> dict:
    """Simulate an impulsive avoidance burn and ALWAYS rescreen.

    This is the core numeric engine. It is:
    - async/scoped friendly (pure function, no globals, no I/O)
    - always invokes rescreen/predict_new_pc
    - used both by offline planner (to populate timeline.json) and by the
      live POST /api/simulate_maneuver (what-if runs in server)

    Returns the predicted_* fields that become part of a recommendation.
    """
    miss0 = float(event.get("miss_distance_km", 0.0))
    # pc0 not needed directly; rescreen will use original
    t_days = float(lead_time_hours) / 24.0
    # growth: DRIFT_KM_PER_MPS_PER_DAY km per (m/s * day) for along-track (and conservative for others)
    growth = DRIFT_KM_PER_MPS_PER_DAY * abs(float(delta_v_m_s)) * t_days
    pred_miss = miss0 + growth
    # ALWAYS RESCREEN
    pred_pc = rescreen(event, pred_miss)
    return {
        "predicted_miss_km": round(pred_miss, 2),
        "predicted_pc": pred_pc,
        "delta_miss_km": round(growth, 2),
        "burn_direction_used": str(burn_direction),
        "maneuver_object_id": int(maneuver_object_id),
    }


def choose_maneuver_object_id(event: dict, catalog: list[dict]) -> int:
    """Pick which satellite executes the burn.

    Heuristic for demo: if one of the pair is IRIDIUM-33 (the operational asset
    in the 2009 historical case and the injected golden event), choose it.
    Falls back to primary then secondary.
    """
    prim = event.get("primary")
    sec = event.get("secondary")
    name_map = {int(c["norad_id"]): str(c.get("name", "")) for c in (catalog or [])}

    def is_iridium(nid):
        if nid is None:
            return False
        return "IRIDIUM" in name_map.get(int(nid), "").upper()

    if prim is not None and is_iridium(prim):
        return int(prim)
    if sec is not None and is_iridium(sec):
        return int(sec)
    if prim is not None:
        return int(prim)
    if sec is not None:
        return int(sec)
    return IRIDIUM_33_NORAD


def compute_cam(event: dict, catalog: list[dict] | None = None) -> dict:
    """Deterministic Collision Avoidance Maneuver (CAM) suggestion.

    Decision:
      - if Pc < PC_HIGH_RISK → MONITOR (no burn)
      - else → MANEUVER with small along-track Δv (demo value 0.05 m/s @ 18 h)
    Object selection prefers the operational Iridium-33 for the golden event.
    All values are numbers only; narration lives in planner/trace.
    """
    catalog = catalog or []
    pc = float(event.get("probability_of_collision", 0.0))
    miss = float(event.get("miss_distance_km", 0.0))

    if pc < PC_HIGH_RISK:
        oid = choose_maneuver_object_id(event, catalog)
        return {
            "action": "MONITOR",
            "maneuver_object_id": oid,
            "delta_v_m_s": 0.0,
            "burn_direction": "none",
            "lead_time_hours": 0.0,
            "reason": f"Pc {pc:.2e} below CARA red line {PC_HIGH_RISK}",
        }

    # High-risk (CARA red): propose concrete burn
    oid = choose_maneuver_object_id(event, catalog)
    # Small, realistic Δv that (with 18 h lead) drives Pc well below threshold
    # using the growth + rescreen model. Matches doc example scale (0.05 m/s).
    dv = 0.05
    direction = "along-track"
    lead = 18.0
    return {
        "action": "MANEUVER",
        "maneuver_object_id": oid,
        "delta_v_m_s": dv,
        "burn_direction": direction,
        "lead_time_hours": lead,
        "reason": f"CARA red (Pc={pc:.2e}, miss={miss} km); {DRIFT_KM_PER_MPS_PER_DAY}*dv*t growth model",
    }
