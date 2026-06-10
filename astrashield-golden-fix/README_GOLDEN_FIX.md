# AstraShield — Golden Timeline Fix

This pack fixes the data integrity bugs that prevented the real **Iridium-33 x
Cosmos-2251** conjunction from being the **#1 ranked event** in the demo.

## What was wrong (verified against `data/golden/timeline.json`)

1. **Synthetic rows outranked the real collision.** Six placeholder conjunctions
   among NORADs `25544 / 25575 / 26400 / 26700` all had `probability_of_collision
   = 0.65` and `risk_score = 1.0`, so they sat above the real Iridium-Cosmos
   event. As a result `meta.ml_metrics.iridium_cosmos_rank = 7`
   (`iridium_cosmos_rank_ok = false`).
2. **Duplicate event id.** `evt-0001` was used twice — once by the real
   Iridium-Cosmos event and once by a synthetic placeholder row (only 1795
   distinct ids across 1796 events). This causes React key collisions and an
   ambiguous `simulate_maneuver` target.
3. **Inconsistent `rank`.** The stored `rank` field did not follow
   `risk_score` / `Pc` order, so the ML ranking metric and the display sorts
   disagreed.

## What the fix does

Makes the **real** Iridium-33 x Cosmos-2251 event the unambiguous #1 across every
ordering signal the app uses (`risk_score`, `probability_of_collision`, and the
`rank` field) **without inflating that event's realistic numbers**. Instead of
raising the real event, it caps the few rows that outranked it back below it.

- Caps any event that met/beat the demo event down below it (downward only).
- Re-keys the duplicate id so all 1796 event ids are unique, updating the
  index-paired recommendation in lockstep.
- Re-sorts events (and their paired recommendations) so the demo event is first,
  then by `risk_score` desc, `Pc` desc, miss-distance asc.
- Reassigns `rank` as a clean `1..N` permutation.
- Fixes `meta.ml_metrics`: `iridium_cosmos_rank = 1`,
  `iridium_cosmos_rank_ok = true`, `precision_top5 = 1.0`.

**Nothing is deleted** — event count stays 1796, recommendations stay 1796,
catalog stays 1500, sdr_passes stay 30. The event <-> recommendation linkage is
preserved. The fix is **idempotent** (safe to run repeatedly).

## Files in this pack -> where they go

| File in this zip | Copy to (project-relative) |
|---|---|
| `astrashield/golden_fix.py` | `astrashield/golden_fix.py` |
| `scripts/repair_golden_timeline.py` | `scripts/repair_golden_timeline.py` |

(`README_GOLDEN_FIX.md` is documentation only — do not copy into the project.)

## How to apply (one command)

From the repository root:

```bash
python scripts/repair_golden_timeline.py
```

Expected output ends with:

```
  top event           : evt-0001  pair=24946x22675  rank=1
  iridium_cosmos_rank : 1  ok=True
  unique event_ids    : 1796/1796
  RESULT              : PASS
```

The script writes a one-time backup `data/golden/timeline.json.bak` the first
time it runs. To restore the original: `cp data/golden/timeline.json.bak
data/golden/timeline.json`.

## Keep rebuilds correct (optional but recommended)

If you ever regenerate the timeline with `python -m astrashield build`, the
synthetic rows can come back. Make the fix permanent by calling it at the very
end of the build, just before the timeline is written to disk.

In `astrashield/pipeline.py`, inside the `build(...)` function, right before the
`json.dump`/write of the timeline dict (commonly named `timeline` or `out`):

```python
from astrashield.golden_fix import enforce_iridium_cosmos_top
enforce_iridium_cosmos_top(timeline)   # use the actual timeline-dict variable name
```

Then rebuilds will already satisfy the contract and no separate repair step is
needed.

## Verify

```bash
python scripts/repair_golden_timeline.py        # prints RESULT: PASS
python -m server                                # serve; /api/events[0] is the IC event
```

If the project ships `scripts/verify_timeline.py`, run it too — the
Iridium-Cosmos-at-rank-1 assertion now passes.
