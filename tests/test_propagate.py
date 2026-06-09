"""Tests for Phase 3: propagate.

Vallado cases, ISS sanity (per task #3).
Offline, fast, uses fixture from #4 (small_catalog.json), imports from config, pytest.approx for floats.
No net/LLM.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from pytest import approx

from config import CPA_SIGMA_KM, DEMO_FORCED_NORADS, DRIFT_KM_PER_MPS_PER_DAY, EARTH_RADIUS_KM, MU_KM3_S2, PROPAGATION_DAYS, PROPAGATION_STEP_SECONDS, DEMO_SIM_START_UTC, SIM_START_UTC, SIM_END_UTC
from propagate.propagate import (
    VALLADO_CASES,
    load_catalog,
    run_propagation,
    validate_iss_sanity,
    validate_vallado,
)


def test_propagate_vallado_cases_deltas():
    """Vallado SGP4-VER embedded cases: epoch deltas within tolerance (spot check at epoch)."""
    assert len(VALLADO_CASES) >= 2
    for case in VALLADO_CASES:
        from sgp4.api import Satrec

        sat = Satrec.twoline2rv(case["l1"], case["l2"])
        jd = sat.jdsatepoch
        fr = sat.jdsatepochF
        _, r, v = sat.sgp4(jd, fr)
        dr = float(np.linalg.norm(r - case["ref_r"]))
        dv = float(np.linalg.norm(v - case["ref_v"]))
        # per design: expect ~<1km at epoch
        assert dr == approx(0.0, abs=2.0)  # tolerant for embedded subset
        assert dv == approx(0.0, abs=0.01)


def test_propagate_iss_sanity_on_fixture_states(tmp_path, monkeypatch):
    """ISS (25544) sanity: alt ~400-420km, |v|~7.66 km/s using fixture catalog (isolated)."""
    # Use #4 fixture small_catalog which includes ISS
    catalog = json.loads(Path("data/golden/fixtures/small_catalog.json").read_text(encoding="utf-8"))
    assert any(c["norad_id"] == 25544 for c in catalog)

    # Build isolated minimal timeline for run_propagation (fast, 3 objs)
    tmp_golden = tmp_path / "data" / "golden"
    tmp_golden.mkdir(parents=True, exist_ok=True)
    tmp_tl = tmp_golden / "timeline.json"
    tl = {
        "meta": {
            "sim_start_utc": DEMO_SIM_START_UTC,
            "step_seconds": PROPAGATION_STEP_SECONDS,
            "propagation_days": PROPAGATION_DAYS,
        },
        "catalog": catalog,
    }
    tmp_tl.write_text(json.dumps(tl), encoding="utf-8")

    import config as cfg
    import propagate.propagate as pmod

    tmp_pos = tmp_path / "pos_iss_test.npy"
    tmp_vel = tmp_path / "vel_iss_test.npy"
    monkeypatch.setattr(cfg, "POSITIONS_NPY", str(tmp_pos))
    monkeypatch.setattr(cfg, "VELOCITIES_NPY", str(tmp_vel))
    monkeypatch.setattr(pmod, "TIMELINE_PATH", str(tmp_tl))
    monkeypatch.setattr(pmod, "POSITIONS_NPY", str(tmp_pos))
    monkeypatch.setattr(pmod, "VELOCITIES_NPY", str(tmp_vel))

    positions, velocities, norads = run_propagation()
    assert 25544 in norads
    idx = norads.index(25544)
    r0 = positions[idx, 0]
    v0 = velocities[idx, 0]
    alt = float(np.linalg.norm(r0) - EARTH_RADIUS_KM)
    speed = float(np.linalg.norm(v0))

    # Use pytest.approx per constraints
    assert alt == approx(400.0, abs=50.0)  # broad LEO per validate_iss_sanity 380-450
    assert speed == approx(7.66, abs=0.2)

    # Also direct call to iss sanity func (smoke, uses print but exercises)
    validate_iss_sanity(positions, velocities, norads)


def test_propagate_validate_vallado_smoke():
    """Embedded Vallado validation (pure, no net, always fast)."""
    validate_vallado()  # must not raise


def test_propagate_config_imports_and_grid_size():
    """Imports from config, grid math matches PROPAGATION_* constants."""
    n_steps = int(PROPAGATION_DAYS * 86400 / PROPAGATION_STEP_SECONDS) + 1
    assert n_steps == 10081
    # load_catalog uses timeline but fixture-driven in other tests
    assert PROPAGATION_DAYS == 7
    # DEMO_SIM_START_UTC / EARTH_RADIUS_KM now imported to eliminate date/radius literals (from config)
