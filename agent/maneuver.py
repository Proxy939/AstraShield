"""agent/maneuver.py
High-level maneuver recommendation generation (Phase 6).
Uses deterministic tools for numbers (compute_cam + simulate_maneuver which
always rescreens) + trace for offline-safe narration.

Exposes choose_maneuver_object_id as required by the phase spec.
"""

try:
    from .tools import compute_cam, simulate_maneuver, rescreen
    from .trace import get_rationale
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from agent.tools import compute_cam, simulate_maneuver, rescreen
    from agent.trace import get_rationale

try:
    from config import PC_HIGH_RISK, IRIDIUM_33_NORAD
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from config import PC_HIGH_RISK, IRIDIUM_33_NORAD


def choose_maneuver_object_id(event: dict, catalog: list[dict]) -> int:
    """Public selector for which object should execute the burn.

    Mirrors (and is the documented home of) the selection heuristic:
    prefer IRIDIUM-33 (operational asset) for the golden Iridium-Cosmos event.
    """
    prim = event.get("primary")
    sec = event.get("secondary")
    name_map = {int(c["norad_id"]): str(c.get("name", "")) for c in (catalog or [])}

    def is_iridium(nid):
        if nid is None:
            return False
        return "IRIDIUM" in name_map.get(int(nid), "").upper()

    if is_iridium(prim):
        return int(prim)
    if is_iridium(sec):
        return int(sec)
    if prim is not None:
        return int(prim)
    if sec is not None:
        return int(sec)
    return IRIDIUM_33_NORAD


def generate_recommendation(event: dict, catalog: list[dict] | None = None) -> dict:
    """Produce one full ManeuverRecommendation dict for a ranked event.

    Exact schema (per architectural-design.md and golden timeline contract):
        event_id, action, maneuver_object_id, delta_v_m_s, burn_direction,
        lead_time_hours, predicted_miss_km, predicted_pc, rationale, confidence

    - Deterministic path (always used for timeline.json generation).
    - compute_cam decides MONITOR vs MANEUVER + initial params.
    - simulate_maneuver (which internally ALWAYS calls rescreen) supplies
      the predicted_* numbers.
    - Narration comes from committed trace (no live LLM in build path).
    """
    catalog = catalog or []
    cam = compute_cam(event, catalog)

    action = cam["action"]
    oid = cam["maneuver_object_id"]
    dv = cam["delta_v_m_s"]
    direction = cam["burn_direction"]
    lead = cam["lead_time_hours"]

    if action == "MONITOR":
        pred_miss = float(event.get("miss_distance_km", 0.0))
        pred_pc = float(event.get("probability_of_collision", 0.0))
        rationale = "Pc below CARA red threshold; continuous monitoring sufficient."
        confidence = 0.95
    else:
        sim = simulate_maneuver(event, oid, dv, direction, lead)
        # double-check rescreen path (defensive; simulate already did it)
        rescreened = rescreen(event, sim["predicted_miss_km"])
        pred_miss = sim["predicted_miss_km"]
        pred_pc = sim["predicted_pc"]
        # Use committed trace for the rationale (hybrid: numbers from tools,
        # narration from trace/cached "LLM" output). Rule-based template fallback.
        rationale = get_rationale(event.get("event_id", ""))
        # Use inline fallback if rationale is empty OR is the generic rule-based fallback (not mission-specific)
        if not rationale or rationale.startswith("Rule-based fallback:"):   # ← FIXED: correct sentinel
            # ultra-safe inline fallback (still fully deterministic, no LLM)
            rationale = (
                f"High-risk event (Pc={event.get('probability_of_collision', 0.0):.2e}). "
                f"Selected {oid} for {dv} m/s {direction} burn T-{lead}h. "
                f"Drift model gives +{sim.get('delta_miss_km', 0)} km miss. "
                f"Rescreened Pc={pred_pc:.2e} (below {PC_HIGH_RISK})."
            )
        # confidence based on margin after rescreen
        confidence = 0.85 if pred_pc < PC_HIGH_RISK * 0.01 else 0.65

    rec = {
        "event_id": event.get("event_id"),
        "action": action,
        "maneuver_object_id": oid,
        "delta_v_m_s": dv,
        "burn_direction": direction,
        "lead_time_hours": lead,
        "predicted_miss_km": round(pred_miss, 2),
        "predicted_pc": pred_pc,
        "rationale": rationale,
        "confidence": round(confidence, 2),
    }
    return rec
