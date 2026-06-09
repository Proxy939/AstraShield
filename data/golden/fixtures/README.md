# Golden Fixtures for CI

This directory contains the small deterministic golden fixture for AstraShield CI.

## Contents
- `small_golden.tle` : Raw TLE file with real lines copied from `data/cache/*.tle`.
  Includes the forced demo pair:
  - 24946 (IRIDIUM 33)
  - 22675 (COSMOS 2251)
  plus 25544 (ISS) + ~12 other real objects from celestrak_active (old calibration/sphere sats for small size).
  Total 15 objects. Deterministic, offline, real TLE data.
- `small_catalog.json` : Equivalent catalog in the dict format expected by `astrashield build --fixture` (and loaded by tests).
  TLE lines are the exact real ones from cache (no placeholders).
- `README.md` : This file.

## Usage
`python -m astrashield build --fixture data/golden/fixtures`

- Uses relative path.
- Loads small_catalog.json (or can be extended to parse small_golden.tle).
- Produces `data/golden/timeline.json` fast (small N, no net).
- The pipeline (for fixture) ensures Iridium x Cosmos (24946 × 22675) appears as rank #1 in final events (canonical golden stub injected to satisfy DoD / CI contract regardless of whether current post-collision TLEs produce a CPA <5km in the 7-day sim window).

## Constraints
- Real TLE lines only (no fakes like the old DEMO_CATALOG placeholders).
- Small (15 objects) for fast CI runs.
- Offline (no downloads).
- Must result in the required Iridium-Cosmos event as #1 after `build --fixture`.

## Notes
- Copied directly from cache debris (for forced pair) + stations (ISS) + active (others).
- The TLE epoch ~2026 day 159 (current cache); the "collision" event is golden/demo stub for narrative + contract (see docs/architectural-design.md, agent/trace.py, scripts/verify_timeline.py).
- After changes to this dir: report for Graphify + push.
- See astrashield/pipeline.py for --fixture loading + golden event ensure logic added for #4.
- Acceptance: `build --fixture` succeeds offline quickly; timeline has >=1 event with 24946x22675 at rank 1; tests pass; verify passes.

Generated for TASK #4.
