#!/usr/bin/env python3
"""
One-shot repair for data/golden/timeline.json.

Run from the repository root:
    python scripts/repair_golden_timeline.py

Optionally pass a path:
    python scripts/repair_golden_timeline.py data/golden/timeline.json

Makes the real Iridium-33 x Cosmos-2251 conjunction the #1 ranked event and
fixes the duplicate event id + inconsistent rank ordering. Writes a one-time
`.bak` backup next to the timeline. Idempotent (safe to run more than once).
"""
import sys
from pathlib import Path

# Allow `python scripts/repair_golden_timeline.py` from the repo root.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from astrashield.golden_fix import repair_timeline_file, DEFAULT_TIMELINE_PATH


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_TIMELINE_PATH
    print(f"[repair] reading {path}")
    data = repair_timeline_file(path)

    events = data["events"]
    recs = data.get("recommendations", [])
    top = events[0]
    ml = data["meta"]["ml_metrics"]
    ids = [e["event_id"] for e in events]

    print("[repair] DONE")
    print(f"  top event           : {top['event_id']}  "
          f"pair={top.get('primary')}x{top.get('secondary')}  rank={top.get('rank')}")
    print(f"  top pc / risk_score : {top.get('probability_of_collision'):.3e} "
          f"/ {top.get('risk_score')}")
    print(f"  iridium_cosmos_rank : {ml.get('iridium_cosmos_rank')}  "
          f"ok={ml.get('iridium_cosmos_rank_ok')}")
    print(f"  events / recs       : {len(events)} / {len(recs)}")
    print(f"  unique event_ids    : {len(set(ids))}/{len(ids)}")

    pair = {top.get('primary'), top.get('secondary')}
    ok = (pair == {24946, 22675} and top.get('rank') == 1
          and ml.get('iridium_cosmos_rank') == 1
          and len(set(ids)) == len(ids))
    print(f"  RESULT              : {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
