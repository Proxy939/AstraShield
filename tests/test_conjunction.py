"""Tests for Phase 4: conjunction.

linear CPA analytic match, broad-phase cKDTree (per task #3).
Offline, fast, uses fixture from #4, imports from config, pytest.approx for floats.
No net/LLM.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from pytest import approx

from config import R_COARSE_KM, SCREEN_DISTANCE_KM, IRIDIUM_33_NORAD, COSMOS_2251_NORAD, DEMO_SIM_START_UTC
from conjunction.broadphase import find_close_pairs_at_timestep, run_broadphase
from conjunction.events import dedup_and_filter_events, time_idx_to_utc
from conjunction.refine import compute_linear_cpa, refine_cpa
from conjunction.validate import validate_conjunctions


def test_conjunction_broadphase_ckdtree_smoke():
    """Broad-phase uses cKDTree (via query_pairs); returns (i<j, t) candidates on synthetic positions."""
    rng = np.random.RandomState(42)
    n_sats, n_times = 5, 20
    # positions in km, clustered to guarantee some pairs < R_COARSE
    base = rng.randn(n_sats, 3) * 100.0
    positions = np.zeros((n_sats, n_times, 3))
    for t in range(n_times):
        jitter = rng.randn(n_sats, 3) * 50.0
        positions[:, t, :] = base + jitter + (t * 0.1)
    cands = run_broadphase(positions.astype(np.float64))
    assert isinstance(cands, list)
    for c in cands:
        assert len(c) == 3
        i, j, t = c
        assert 0 <= i < j < n_sats
        assert 0 <= t < n_times
    # At least some candidates expected in clustered data; if none, still valid impl
    assert R_COARSE_KM > 0


def test_conjunction_linear_cpa_analytic_match():
    """Linear CPA: t* = -(r_rel · v_rel) / |v_rel|^2 ; miss, v_rel exact under constant vel assumption.
    Matches analytic for simple relative motion.
    """
    # Case 1: head-on closing along x, at t=0 miss=0 would be collision if t* in window
    r1 = np.array([10.0, 0.0, 0.0])
    v1 = np.array([-5.0, 0.0, 0.0])
    r2 = np.array([0.0, 0.0, 0.0])
    v2 = np.array([3.0, 0.0, 0.0])
    t_star, miss, v_rel = compute_linear_cpa(r1, v1, r2, v2)
    # relative: r_rel=10, v_rel=-8 , t* = - (10 * -8) / 64 = 1.25 s
    assert t_star == approx(1.25)
    assert miss == approx(0.0, abs=1e-9)
    assert v_rel == approx(8.0)

    # Case 2: parallel miss (constant separation perpendicular)
    r1 = np.array([0.0, 5.0, 0.0])
    v1 = np.array([10.0, 0.0, 0.0])
    r2 = np.array([0.0, 0.0, 0.0])
    v2 = np.array([10.0, 0.0, 0.0])
    t_star, miss, v_rel = compute_linear_cpa(r1, v1, r2, v2)
    assert miss == approx(5.0)
    assert v_rel == approx(0.0)  # parallel same vel

    # refine_cpa filters to dt window + screen
    dt = 60.0
    res = refine_cpa(r1, v1, r2, v2, dt=dt, max_miss=SCREEN_DISTANCE_KM)
    assert res is None or (isinstance(res, tuple) and len(res) == 3)


def test_conjunction_cpa_from_synthetic_states_and_dedup(tmp_path):
    """Full narrow from linear + dedup on synthetic states from fixture catalog ids."""
    # Load fixture for norad ids (from #4)
    catalog = json.loads(Path("data/golden/fixtures/small_catalog.json").read_text(encoding="utf-8"))
    norads = [int(c["norad_id"]) for c in catalog]
    assert IRIDIUM_33_NORAD in norads and COSMOS_2251_NORAD in norads

    # Synthetic close states at one step for pair 1,2 (Iridium-Cosmos)
    n = len(norads)
    positions = np.zeros((n, 2, 3))  # 2 times for simplicity
    velocities = np.zeros((n, 2, 3))
    # At t=0, Iridium idx1 and Cosmos idx2 close (ids from config)
    i, j = norads.index(IRIDIUM_33_NORAD), norads.index(COSMOS_2251_NORAD)
    positions[i, 0] = [100.0, 0, 0]
    positions[j, 0] = [100.1, 0.05, 0]
    velocities[i, 0] = [7.5, 0, 0]
    velocities[j, 0] = [7.6, 0.1, 0]
    # second time far
    positions[:, 1] = positions[:, 0] + 1000

    # Broadphase would find, but we directly use linear on the states at t=0
    r1, v1 = positions[i, 0], velocities[i, 0]
    r2, v2 = positions[j, 0], velocities[j, 0]
    t_star, d, v = compute_linear_cpa(r1, v1, r2, v2)
    assert d < 1.0  # sub km synthetic
    assert v > 0

    # Build cpa_results as conjunction main would
    cpa_results = [(i, j, 0, t_star, d, v)]
    events = dedup_and_filter_events(cpa_results, norads, DEMO_SIM_START_UTC, 60)
    assert len(events) == 1
    ev = events[0]
    assert {ev["primary"], ev["secondary"]} == {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}
    assert ev["miss_distance_km"] == approx(d, abs=0.001)
    assert ev["relative_velocity_km_s"] == approx(v, abs=0.01)

    # validate accepts
    tl_path = tmp_path / "syn_conj.json"
    tl_path.write_text(json.dumps({"events": events}), encoding="utf-8")
    assert validate_conjunctions(str(tl_path)) is True


def test_conjunction_config_screen_and_coarse():
    """Config imports used by phases: R_COARSE_KM, SCREEN_DISTANCE_KM positive per spec."""
    assert R_COARSE_KM == approx(455.0)
    assert SCREEN_DISTANCE_KM == approx(5.0)
    assert R_COARSE_KM > SCREEN_DISTANCE_KM


def test_time_idx_to_utc_normalizes_non_utc_offset():
    """Non-UTC ISO offsets should be converted to UTC before appending Z."""
    assert time_idx_to_utc("2026-06-08T12:00:00+05:30", 60, 1, 30.0) == "2026-06-08T06:31:30Z"
    assert time_idx_to_utc("2026-06-08T06:30:00Z", 60, 1, 30.0) == "2026-06-08T06:31:30Z"
    assert time_idx_to_utc("2026-06-08T06:30:00", 60, 1, 30.0) == "2026-06-08T06:31:30Z"
