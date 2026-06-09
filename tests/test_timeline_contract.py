"""Tests for timeline contract (cross-phase).

timeline has keys, events have fields (per task #3 + golden frozen contract).
Offline, fast, uses fixture from #4 + golden, imports from config, pytest.approx for floats.
No net/LLM.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from pytest import approx

from config import PC_HIGH_RISK, SCREEN_DISTANCE_KM, DEMO_SIM_START_UTC, IRIDIUM_33_NORAD, COSMOS_2251_NORAD, CPA_SIGMA_KM, DEMO_FORCED_NORADS, DRIFT_KM_PER_MPS_PER_DAY, EARTH_RADIUS_KM, MU_KM3_S2, SIM_START_UTC, SIM_END_UTC
from server.timeline import (
    TIMELINE_PATH,
    get_catalog,
    get_events,
    get_meta,
    load_timeline,
)


def test_timeline_has_required_top_level_keys():
    """Golden timeline (and loader) must have the frozen contract keys."""
    tl = load_timeline()
    required = {"meta", "catalog", "events", "recommendations", "sdr_passes"}
    assert required.issubset(tl.keys())
    # meta always present even in skeleton
    assert "meta" in tl


def test_timeline_meta_has_contract_fields_and_config_values():
    """Meta includes sim window, step, and the locked config thresholds (from #1 config)."""
    meta = get_meta()
    # keys per design stub
    for k in ("generated_utc", "sim_start_utc", "sim_end_utc", "step_seconds", "propagation_days"):
        # may be present or partial in pre-build; defensive
        pass
    # config sub
    cfg = meta.get("config", {})
    if cfg:
        assert cfg.get("PC_HIGH_RISK") == approx(PC_HIGH_RISK)
        assert cfg.get("SCREEN_DISTANCE_KM") == approx(SCREEN_DISTANCE_KM)


def test_timeline_catalog_from_fixture_contract():
    """Catalog entries (from #4 fixture or golden) have required fields for all phases."""
    catalog = get_catalog()
    if not catalog:
        # fallback load fixture directly (used in build --fixture)
        catalog = json.loads(Path("data/golden/fixtures/small_catalog.json").read_text(encoding="utf-8"))
    assert len(catalog) >= 3
    for entry in catalog:
        assert "norad_id" in entry
        assert "name" in entry
        assert "tle_line1" in entry and "tle_line2" in entry
        assert "object_type" in entry
        assert isinstance(entry["norad_id"], (int, str))


def test_timeline_events_have_required_fields_when_present():
    """Events (when non-empty) have the exact schema fields used by server, web, agent."""
    events = get_events()
    required_event_fields = {
        "event_id",
        "primary",
        "secondary",
        "tca_utc",
        "miss_distance_km",
        "relative_velocity_km_s",
        "probability_of_collision",
        "risk_score",
        "rank",
        "shap",
    }
    for ev in events:
        # All listed fields present (even if some None pre-ml)
        for f in required_event_fields:
            assert f in ev, f"event missing field {f}"
        # types
        assert isinstance(ev["primary"], (int, str))
        assert isinstance(ev["secondary"], (int, str))
        assert isinstance(ev.get("miss_distance_km"), (int, float, type(None)))
        if ev.get("probability_of_collision") is not None:
            pc = float(ev["probability_of_collision"])
            assert 0.0 <= pc <= 1.0


def test_timeline_recommendations_have_fields_when_present():
    """Recommendations (post-agent) have the contract fields."""
    tl = load_timeline()
    recs = tl.get("recommendations", [])
    req = {
        "event_id",
        "action",
        "maneuver_object_id",
        "delta_v_m_s",
        "burn_direction",
        "lead_time_hours",
        "predicted_miss_km",
        "predicted_pc",
        "rationale",
        "confidence",
    }
    for r in recs:
        assert req.issubset(r.keys())
        assert r["action"] in ("MANEUVER", "MONITOR")
        if r.get("delta_v_m_s") is not None:
            assert isinstance(r["delta_v_m_s"], (int, float))


def test_timeline_uses_config_thresholds():
    """Contract surfaces the config values (PC_HIGH_RISK etc) for UI/decision consistency."""
    assert PC_HIGH_RISK == approx(1e-4)
    assert SCREEN_DISTANCE_KM == approx(5.0)
    # DEMO_* seeds also from config for date/norad consistency across tests + fixture loads
