"""Broad-phase conjunction search using scipy cKDTree (per-timestep).

Per Phase 4 architecture:
- Build cKDTree on positions at each discrete timestep.
- query_pairs(r = R_COARSE_KM from config).
- This reduces search space dramatically before narrow CPA refine.
"""

import numpy as np
from scipy.spatial import cKDTree

from config import R_COARSE_KM


def find_close_pairs_at_timestep(positions_t: np.ndarray) -> list[tuple[int, int]]:
    """Given (n_sats, 3) positions at one fixed time, return sorted list of (i, j) with i < j
    where ||pos_i - pos_j|| < R_COARSE_KM.
    """
    n = len(positions_t)
    if n < 2:
        return []
    tree = cKDTree(positions_t)
    pairs = tree.query_pairs(r=R_COARSE_KM)
    # ensure i < j
    return sorted((min(a, b), max(a, b)) for a, b in pairs)


def run_broadphase(positions: np.ndarray) -> list[tuple[int, int, int]]:
    """Run broadphase over all timesteps.

    positions: float64 (n_sats, n_times, 3) TEME km.

    Returns list of candidate (i, j, t_idx) with i < j that were within coarse radius at that sample time.
    Duplicates across adjacent timesteps for same pair are possible (refine/ dedup later).
    """
    n_sats, n_times, _ = positions.shape
    candidates: list[tuple[int, int, int]] = []
    for t in range(n_times):
        pos_t = positions[:, t, :]
        pairs = find_close_pairs_at_timestep(pos_t)
        for i, j in pairs:
            candidates.append((i, j, t))
    return candidates
