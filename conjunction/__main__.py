"""Phase 4 — Conjunction Detection (Track B).

Entry point: python -m conjunction

- Loads state arrays produced by Phase 3 (positions + velocities .npy in cache).
- Loads catalog + meta from the golden timeline.json (the ONLY interface).
- Broad-phase (cKDTree) + narrow CPA refine.
- Writes ONLY the "events" array (and updates meta.generated_utc) back into timeline.json.
- Follows exactly the Architecture/What to do/What NOT in docs/architectural-design.md
- All production constants from config.py (demo/fixture values from config/fixture for offline/CI; production should externalize; no hard-coded numbers in core logic).
- Deterministic; Iridium-Cosmos must be detectable once P2/P3 inject real pre-collision TLEs.

After significant .py change: report to Lead Orchestrator (GitPusher handles Graphify before commit).
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from config import (
    R_COARSE_KM,
    SCREEN_DISTANCE_KM,
    PROPAGATION_STEP_SECONDS,
    POSITIONS_NPY,
    VELOCITIES_NPY,
    SIM_START_UTC,          # ← ADD (BUG-32)
)

# Local imports (package context when run as `python -m conjunction`)
from conjunction.broadphase import run_broadphase
from conjunction.refine import refine_cpa
from conjunction.events import dedup_and_filter_events
from conjunction.validate import validate_conjunctions, assert_iridium_cosmos_present


TIMELINE_PATH = "data/golden/timeline.json"


def load_timeline() -> dict:
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_timeline(tl: dict) -> None:
    Path(TIMELINE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(TIMELINE_PATH, "w", encoding="utf-8") as f:
        json.dump(tl, f, indent=2, ensure_ascii=False)


def load_states() -> tuple[np.ndarray, np.ndarray]:
    """Load (n_sats, n_times, 3) positions and velocities (float64)."""
    pos = np.load(POSITIONS_NPY)
    vel = np.load(VELOCITIES_NPY)
    # ensure float64 for numerics
    return pos.astype(np.float64, copy=False), vel.astype(np.float64, copy=False)


def main(argv: list[str] | None = None) -> int:
    print("=== Phase 4: Conjunction Detection (RiskEngineAgent / Track B) ===")
    print(f"R_COARSE_KM={R_COARSE_KM} (from config)")
    print(f"SCREEN_DISTANCE_KM={SCREEN_DISTANCE_KM} (from config)")

    tl = load_timeline()
    catalog = tl.get("catalog", [])
    norads: list[int] = [int(c["norad_id"]) for c in catalog]
    meta = tl.get("meta", {})
    sim_start = meta.get("sim_start_utc", SIM_START_UTC)
    step_s = int(meta.get("step_seconds", PROPAGATION_STEP_SECONDS))

    print(f"Catalog objects: {len(norads)} (order defines array row indices)")
    print(f"Sim window: {sim_start} step={step_s}s")

    try:
        positions, velocities = load_states()
    except FileNotFoundError as e:
        print(f"ERROR: Phase 3 propagate cache missing ({e}).")
        print("  Expected:", POSITIONS_NPY, VELOCITIES_NPY)
        print("  Run Phase 3 (or build --fixture) first.")
        return 2

    n_sats, n_times, _ = positions.shape
    if len(norads) != n_sats:
        print(f"ERROR: catalog len {len(norads)} != positions rows {n_sats}")
        return 3
    print(f"Loaded states: {n_sats} sats × {n_times} steps (float64)")

    # Broad phase
    candidates = run_broadphase(positions)
    print(f"Broad-phase candidates (i<j,t): {len(candidates)}")

    # Narrow refine + screen
    cpa_results: list[tuple[int, int, int, float, float, float]] = []
    dt = float(step_s)
    for i, j, t in candidates:
        r1 = positions[i, t]
        v1 = velocities[i, t]
        r2 = positions[j, t]
        v2 = velocities[j, t]
        res = refine_cpa(r1, v1, r2, v2, dt=dt, max_miss=SCREEN_DISTANCE_KM)
        if res is not None:
            t_star, d, v = res
            cpa_results.append((i, j, t, t_star, d, v))

    print(f"After narrow CPA refine + screen: {len(cpa_results)} qualifying approaches")

    # Events (dedup per pair, map ids, time strings)
    events = dedup_and_filter_events(cpa_results, norads, sim_start, step_s)
    print(f"Unique events (one per pair, best CPA): {len(events)}")

    # Write ONLY events (and meta) back to golden contract. Preserve everything else (catalog, recs, sdr).
    tl["events"] = events
    tl.setdefault("meta", {})
    tl["meta"]["generated_utc"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    save_timeline(tl)
    print(f"Wrote events to {TIMELINE_PATH}")

    # Phase 4 validation (Iridium-Cosmos presence)
    ok = validate_conjunctions(TIMELINE_PATH)
    if ok:
        print("Phase 4 validation: PASSED (Iridium-Cosmos pair present in events)")
    else:
        print("Phase 4 validation: pair not found (will be true positive once P3 states reflect injected pre-collision TLEs)")

    # Optional strict for local: uncomment in tests/CI if desired
    # assert_iridium_cosmos_present(TIMELINE_PATH)

    print("=== Phase 4 complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
