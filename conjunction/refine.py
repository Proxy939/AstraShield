"""Narrow-phase CPA refinement (linear closest approach + notes on 1s/Newton).

Per Phase 4 architecture:
- For candidate (pair, t) from broadphase, use velocities at the sample time.
- Linear t* = -(r0 · v_rel) / |v_rel|^2   (exact under constant-velocity relative motion assumption).
- Only accept if t* within the [0, dt] step and miss < SCREEN_DISTANCE_KM.
- (Linear solves r(t)·v(t)=0 exactly for straight-line; Newton/1s grid noted for possible future accel but not required for SGP4 short-term steps.)

What NOT to do: do not use grid-step distance as miss; must refine to true CPA.
"""

import numpy as np

from config import PROPAGATION_STEP_SECONDS, SCREEN_DISTANCE_KM


def compute_linear_cpa(
    r1: np.ndarray, v1: np.ndarray, r2: np.ndarray, v2: np.ndarray
) -> tuple[float, float, float]:
    """Compute linear CPA parameters from states at t0.

    Returns:
        t_star (seconds offset from t0; may be outside [0,dt]),
        miss_distance_km,
        relative_velocity_km_s
    """
    r_rel = r1 - r2
    v_rel = v1 - v2
    v2_norm = np.dot(v_rel, v_rel)
    if v2_norm < 1e-12:
        d = float(np.linalg.norm(r_rel))
        return 0.0, d, 0.0
    t_star = -np.dot(r_rel, v_rel) / v2_norm
    r_cpa = r_rel + t_star * v_rel
    d = float(np.linalg.norm(r_cpa))
    v_rel_mag = float(np.linalg.norm(v_rel))
    return t_star, d, v_rel_mag


def refine_cpa(
    r1: np.ndarray,
    v1: np.ndarray,
    r2: np.ndarray,
    v2: np.ndarray,
    dt: float | None = None,
    max_miss: float | None = None,
) -> tuple[float, float, float] | None:
    """Refine candidate to precise CPA.

    Returns (t_star, miss_km, rel_v_km_s) only if 0 <= t_star <= dt AND miss < max_miss,
    else None (filters to screen volume).
    """
    if dt is None:
        dt = float(PROPAGATION_STEP_SECONDS)
    if max_miss is None:
        max_miss = float(SCREEN_DISTANCE_KM)

    t_star, d, v = compute_linear_cpa(r1, v1, r2, v2)
    if 0.0 <= t_star <= dt and d < max_miss:
        return t_star, d, v
    return None
