"""Tests for Phase 6: agent (maneuver recommendations).

deterministic decision Pc > threshold -> MANEUVER, low -> MONITOR (per task #3).
Offline, fast, uses fixture from #4, imports from config, pytest.approx for floats.
No net/LLM.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from pytest import approx

from agent.maneuver import generate_recommendation
from agent.planner import plan_maneuvers, plan_and_attach
from agent.tools import compute_cam
from config import CPA_SIGMA_KM, DEMO_FORCED_NORADS, DRIFT_KM_PER_MPS_PER_DAY, EARTH_RADIUS_KM, IRIDIUM_33_NORAD, COSMOS_2251_NORAD, MU_KM3_S2, PC_HIGH_RISK, SIM_START_UTC, SIM_END_UTC


def _load_demo_catalog() -> list[dict]:
    return json.loads(Path("data/golden/fixtures/small_catalog.json").read_text(encoding="utf-8"))


def test_agent_deterministic_decision_high_pc_maneuver():
    """Core deterministic rule (in tools.compute_cam): Pc > PC_HIGH_RISK (or >=) yields MANEUVER."""
    catalog = _load_demo_catalog()
    high_pc = PC_HIGH_RISK * 3.0  # > config.PC_HIGH_RISK (demo from golden fixture)
    event = {
        "event_id": "evt-high",
        "primary": IRIDIUM_33_NORAD,
        "secondary": COSMOS_2251_NORAD,
        "miss_distance_km": 0.05,
        "probability_of_collision": high_pc,
    }
    cam = compute_cam(event, catalog)
    assert cam["action"] == "MANEUVER"
    assert cam["delta_v_m_s"] > 0
    assert cam["burn_direction"] == "along-track"
    assert cam["lead_time_hours"] > 0

    # Also via generate path (used by planner)
    rec = generate_recommendation(event, catalog)
    assert rec["action"] == "MANEUVER"
    assert rec["predicted_pc"] <= high_pc  # after rescreen sim lower


def test_agent_deterministic_decision_low_pc_monitor():
    """Low Pc (< threshold) -> MONITOR (delta=0, no burn)."""
    catalog = _load_demo_catalog()
    low_pc = PC_HIGH_RISK / 5.0
    event = {
        "event_id": "evt-low",
        "primary": 25544,
        "secondary": IRIDIUM_33_NORAD,
        "miss_distance_km": 50.0,
        "probability_of_collision": low_pc,
    }
    cam = compute_cam(event, catalog)
    assert cam["action"] == "MONITOR"
    assert cam["delta_v_m_s"] == 0.0
    assert cam["burn_direction"] == "none"
    assert cam["lead_time_hours"] == 0.0

    rec = generate_recommendation(event, catalog)
    assert rec["action"] == "MONITOR"
    assert rec["delta_v_m_s"] == approx(0.0)


def test_agent_plan_maneuvers_uses_threshold_from_config():
    """plan_maneuvers (entry) dispatches per Pc vs config threshold, produces recs (deterministic, no LLM)."""
    catalog = _load_demo_catalog()
    tl = {
        "events": [
            {"event_id": "e1", "primary": IRIDIUM_33_NORAD, "secondary": COSMOS_2251_NORAD, "miss_distance_km": 0.1, "probability_of_collision": PC_HIGH_RISK + 1e-5},
            {"event_id": "e2", "primary": 25544, "secondary": IRIDIUM_33_NORAD, "miss_distance_km": 30.0, "probability_of_collision": PC_HIGH_RISK * 0.01},
        ],
        "catalog": catalog,
    }
    recs = plan_maneuvers(tl, use_live_llm=False)
    assert len(recs) == 2
    actions = {r["action"] for r in recs}
    assert "MANEUVER" in actions
    assert "MONITOR" in actions


def test_agent_config_threshold_import():
    """Must import PC_HIGH_RISK from config (locked)."""
    assert PC_HIGH_RISK == approx(1e-4)
    assert PC_HIGH_RISK > 0
    # norad seeds now from config too (avoids literals; fixture-driven tests use small_catalog.json)
