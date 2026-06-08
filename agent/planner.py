"""agent/planner.py
Hybrid Agentic Maneuver Planner (Phase 6).

LOCKED ARCHITECTURE (architectural-design.md):
- Deterministic tools (compute_cam, simulate_maneuver, rescreen) compute the numbers.
- LLM (only) orchestrates/narrates the decision.
- Strong rule-based / decision-tree fallback for full offline determinism.
- **NEVER call live LLM inside the build path that generates timeline.json**.
  The live/ollama path (if implemented later) is for interactive narration only.
- Always rescreen after any simulated burn.
- Output exactly the recommendation schema consumed by timeline.json and Phase 7.

This module is the batch orchestrator. It is 100% deterministic when used by
agent/__main__.py (the path that mutates data/golden/timeline.json).
"""

from typing import Any

try:
    from .maneuver import generate_recommendation, choose_maneuver_object_id
    from .trace import get_decision_trace
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from agent.maneuver import generate_recommendation, choose_maneuver_object_id
    from agent.trace import get_decision_trace

try:
    from config import PC_HIGH_RISK
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from config import PC_HIGH_RISK


def plan_maneuvers(
    timeline: dict[str, Any], use_live_llm: bool = False
) -> list[dict[str, Any]]:
    """Main entry point for Phase 6.

    Reads the ranked events (from Phase 5) that are present in the golden
    timeline.json, produces a list of recommendations (one per high-risk event),
    and returns them so the caller (agent/__main__.py) can write them back.

    The `use_live_llm` flag is accepted for API compatibility with hypothetical
    interactive paths, but is **ignored** (and documented as such) inside any
    build that touches timeline.json. The rule-based+trace path is always taken.
    """
    if use_live_llm:
        # Explicit guard: live LLM is forbidden in the offline build path.
        # This would be the place to call ollama / cached-trace-LLM if we were
        # in an interactive narration session (outside build).
        # For timeline generation we deliberately fall through to the
        # deterministic rule-based implementation below.
        pass  # never reached for build

    events: list[dict] = timeline.get("events", []) or []
    catalog: list[dict] = timeline.get("catalog", []) or []

    recommendations: list[dict] = []

    for event in events:
        pc = float(event.get("probability_of_collision", 0.0))
        if pc >= PC_HIGH_RISK:
            # Hybrid path (locked): tools for numbers + trace for narration.
            # generate_recommendation internally calls compute_cam + simulate_maneuver
            # (the latter always rescreens) and pulls rationale from committed trace.
            rec = generate_recommendation(event, catalog)
            # NOTE: _trace intentionally NOT attached here. The public recommendation
            # schema written to timeline.json (and served by Phase 7) must be exactly
            # the fields listed in architectural-design.md. Callers that need the
            # internal trace can use get_decision_trace directly (tests, debug, future UI).
            recommendations.append(rec)
        else:
            # Still emit a MONITOR rec so the UI always has coverage for every event.
            rec = generate_recommendation(event, catalog)
            recommendations.append(rec)

    return recommendations


def plan_and_attach(timeline: dict[str, Any]) -> dict[str, Any]:
    """Convenience: mutate a copy of timeline in-place with recommendations.

    Returns the (mutated) timeline dict. Used by __main__ and tests.
    Does NOT write to disk — caller owns persistence (see agent/__main__.py).
    """
    recs = plan_maneuvers(timeline)
    out = dict(timeline)  # shallow ok; lists are replaced
    out["recommendations"] = recs
    return out


# For direct introspection / future hybrid extension (still no live calls here)
def is_live_llm_allowed_in_build() -> bool:
    """Always False for the timeline.json generation path (per spec)."""
    return False
