"""Phase 3 — Orbit Propagation (Track A / DataDynamicsAgent).

Entry point: python -m propagate
(or python propagate/__main__.py)

- Loads ONLY catalog (TLEs + norad order) from data/golden/timeline.json (golden contract).
- Builds 7-day @ 60s grid (10,081 steps) using sgp4.api.jday + dateutil.
- Vectorized propagation with SatrecArray.sgp4 (sgp4==2.23) → TEME states.
- Caches (n_sats, n_times, 3) positions.npy + velocities.npy as float32 (per design memory + Phase 4 contract).
- Validates: embedded Vallado SGP4-VER + tcppver spot checks + ISS (25544) alt/v sanity if present.
- Updates ONLY meta.generated_utc + n_catalog in timeline.json (states stay in cache; later phases read npy + catalog).
- Deterministic (catalog order from Phase 2 is authoritative for array rows).
- All production constants from config; fully offline after catalog present; reproducible (demo/fixture values from config/fixture; production should externalize).
- Follows EXACTLY Architecture / What to do / What NOT to do / Definition of Done in docs/architectural-design.md.

After run: data/cache/{positions,velocities}.npy exist, validation printed, timeline lightly touched.

After any .py or architecture file change: report to Lead Orchestrator immediately (via todo_write + explicit status). GitPusher handles Graphify BEFORE commit.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from config import POSITIONS_NPY, VELOCITIES_NPY

# Robust package/script imports (matches conjunction/agent/server patterns)
try:
    from .propagate import run_propagation
except ImportError:
    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE.parent))
    from propagate.propagate import run_propagation


def main(argv: list[str] | None = None) -> int:
    print("=== Phase 3: Orbit Propagation (DataDynamicsAgent / Track A) ===")
    print(f"Cache targets (from config): {POSITIONS_NPY} , {VELOCITIES_NPY}")
    print("Using SatrecArray (vectorized) + pinned sgp4==2.23 + numpy")

    try:
        positions, velocities, norads = run_propagation()
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        print("  Run Phase 2 (python -m ingest) first to populate data/golden/timeline.json catalog.")
        return 2
    except (ValueError, RuntimeError, OSError, AttributeError, TypeError) as e:
        # other propagation errors (data, calc, npy issues); FileNotFound already handled specifically above
        print(f"ERROR during propagation: {e}")
        return 3

    n_sats, n_times, _ = positions.shape
    print(f"States: {n_sats} sats × {n_times} times × 3 (float32 on disk)")
    print(f"NORAD order (first/last): {norads[:3]} ... {norads[-3:]}")

    # Quick on-disk check (float32)
    pos_disk = np.load(POSITIONS_NPY)
    vel_disk = np.load(VELOCITIES_NPY)
    print(f"Loaded from cache: pos.dtype={pos_disk.dtype}, shape={pos_disk.shape}")

    # DoD summary
    if n_sats > 0 and n_times > 10000:
        print("Phase 3 validation: PASSED (states cached, Vallado + ISS checks emitted above)")
    else:
        print("Phase 3 validation: CHECK (see above)")

    print(f"Phase 3 complete. States ready for Phase 4 (conjunction) at {POSITIONS_NPY}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
