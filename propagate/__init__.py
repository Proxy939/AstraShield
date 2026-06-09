"""propagate — Phase 3 (SGP4 Propagation) package (Track A / DataDynamicsAgent).

Per docs/architectural-design.md:
- Consumes curated catalog (TLEs) ONLY from data/golden/timeline.json.
- Uses vectorized SatrecArray.sgp4 (sgp4==2.23) over full catalog × time grid.
- Time grid: PROPAGATION_DAYS=7, PROPAGATION_STEP_SECONDS=60 → 10,080 steps.
- Outputs (n_sats, n_times, 3) pos/vel in TEME (km, km/s), cached as float32 .npy (POSITIONS_NPY, VELOCITIES_NPY from config).
- Validates vs Vallado SGP4-VER.TLE + tcppver.out vectors (embedded) + ISS sanity (alt~400-420km, v~7.66km/s, period~92min).
- Writes minimal updates (generated_utc, n_catalog) back to timeline.json ONLY as needed; states live in cache (inter-phase contract).
- Deterministic, offline (after catalog present), pinned stack.
- All production consts from config.py (demo/fixture values from config/fixture for offline reproducibility; production should externalize).

Entry: python -m propagate

What NOT to do (per design):
- Do not loop satellite-by-satellite in Python (use SatrecArray).
- Do not hold float64 for cache — use float32.
- Do not trust SGP4 for period >225 min without flag (we skip deep-space heavy).
- Do not skip Vallado validation or ISS sanity.

Definition of Done: cached state arrays + validation report showing agreement with Vallado + plausible ISS orbit.

After any .py or architecture file change: report to Lead Orchestrator immediately (via todo_write + explicit status). GitPusher will handle Graphify update BEFORE any commit.
"""

from . import propagate  # re-export core

__all__ = ["propagate"]
