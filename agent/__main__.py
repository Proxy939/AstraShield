"""agent/__main__.py
Phase 6 Agentic Maneuver Planner — CLI / build step entry point.

Usage (from repo root):
    python -m agent
    python agent/__main__.py

Responsibilities (per architectural-design.md):
- Read ranked events from the golden data contract (data/golden/timeline.json).
- Run deterministic hybrid planner (tools + rule-based fallback + committed trace).
- NEVER invoke live LLM in this path.
- Write recommendations array back into the same timeline.json (exact schema).
- The resulting file is the ONLY interface consumed by Phase 7 (server only reads).

This is the offline step that "updates timeline.json recommendations".
"""

import json
import sys
from pathlib import Path
from typing import Any

# Robust import so this works both as:
#   python -m agent
#   python agent/__main__.py
#   (and from inside tests with modified sys.path)
try:
    from .planner import plan_maneuvers, plan_and_attach
except ImportError:
    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE.parent))
    from agent.planner import plan_maneuvers, plan_and_attach


TIMELINE_PATH = Path("data/golden/timeline.json")


def load_timeline(path: Path = TIMELINE_PATH) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(
            f"Golden timeline not found at {path}. "
            "Run earlier phases or ensure the stub exists."
        )
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_timeline(timeline: dict[str, Any], path: Path = TIMELINE_PATH) -> None:
    # Write with stable formatting so golden file is diff-friendly and CI-reproducible.
    with path.open("w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2, ensure_ascii=False)
        f.write("\n")  # trailing newline convention


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    print("AstraShield Phase 6 — Agentic Maneuver Planner")
    print(f"  timeline: {TIMELINE_PATH}")
    print(f"  using deterministic rule-based+trace path (live LLM disabled)")

    try:
        timeline = load_timeline()
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    meta = timeline.get("meta", {})
    n_events = len(timeline.get("events", []))
    n_recs_before = len(timeline.get("recommendations", []))
    print(f"  loaded: generated_utc={meta.get('generated_utc')}, events={n_events}, prior_recs={n_recs_before}")

    # Run planner (always the offline deterministic path here)
    recommendations = plan_maneuvers(timeline, use_live_llm=False)

    # Clean any accidental private keys (defensive; planner should already be clean)
    for r in recommendations:
        r.pop("_trace", None)
        r.pop("_internal", None)

    # Attach and persist
    timeline["recommendations"] = recommendations
    save_timeline(timeline)

    print(f"  wrote {len(recommendations)} recommendation(s) to {TIMELINE_PATH}")
    for r in recommendations:
        print(
            f"    - {r.get('event_id')}: {r.get('action')} obj={r.get('maneuver_object_id')} "
            f"dv={r.get('delta_v_m_s')}m/s {r.get('burn_direction')} "
            f"lead={r.get('lead_time_hours')}h "
            f"pred_miss={r.get('predicted_miss_km')}km pred_pc={r.get('predicted_pc'):.2e} "
            f"conf={r.get('confidence')}"
        )

    # Quick validation against contract
    for r in recommendations:
        required = {
            "event_id",
            "action",
            "maneuver_object_id",
            "delta_v_m_s",
            "burn_direction",
            "lead_time_hours",
            "predicted_miss_km",
            "predicted_pc",
            "rationale",
            "confidence",
        }
        missing = required - r.keys()
        if missing:
            print(f"  WARNING: recommendation missing keys {missing}", file=sys.stderr)

    print("Phase 6 complete. timeline.json recommendations updated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
