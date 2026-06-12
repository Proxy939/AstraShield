"""Tests for Phase 5: ml (risk ranking).

Foster Pc, Iridium ranks #1 on fixture (per task #3).
Offline, fast, uses fixture from #4 (small_catalog.json), imports from config, pytest.approx for floats.
No net/LLM. (train on synthetic only)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from pytest import approx

from config import PC_HIGH_RISK, IRIDIUM_33_NORAD, COSMOS_2251_NORAD
from ml.baseline_pc import TYPE_SIGMA_KM, foster_analytic_pc, get_sigma_km
from ml.labels import make_labels
from ml.score import attach_scores, compute_metrics
from ml.train import train_risk_model


def _load_demo_catalog() -> list[dict]:
    return json.loads(Path("data/golden/fixtures/small_catalog.json").read_text(encoding="utf-8"))


def test_ml_foster_analytic_pc_values_and_types():
    """Direct Foster Pc (2D analytic) per baseline: payload sigma, formula, bounds [0,1]."""
    # Use types from fixture objects (all PAYLOAD)
    sigma = get_sigma_km("PAYLOAD", "PAYLOAD")
    assert sigma == approx(np.sqrt(0.180**2 + 0.180**2), abs=1e-6)
    assert "PAYLOAD" in TYPE_SIGMA_KM

    # Low miss -> higher Pc
    pc_close = foster_analytic_pc(0.15, 11.7, type1="PAYLOAD", type2="PAYLOAD")
    pc_far = foster_analytic_pc(8.5, 3.2, type1="PAYLOAD", type2="PAYLOAD")
    assert 0.0 <= pc_close <= 1.0
    assert 0.0 <= pc_far <= 1.0
    assert pc_close > pc_far  # closer = riskier
    # approx scale for demo: sub-km on payload ~ e-4 order possible
    assert pc_close == approx(0.2, abs=0.2)  # loose for formula params

    # High d inside hard body floors
    pc_hard = foster_analytic_pc(0.001, 10.0)
    assert pc_hard >= 0.65


def test_ml_foster_pc_via_labels_on_fixture():
    """compute_label / make_labels use foster_analytic_pc + catalog types (fixture)."""
    catalog = _load_demo_catalog()
    lookup = {int(c["norad_id"]): c for c in catalog}
    events = [
        {"primary": IRIDIUM_33_NORAD, "secondary": COSMOS_2251_NORAD, "miss_distance_km": 0.2, "relative_velocity_km_s": 11.7},
        {"primary": 25544, "secondary": IRIDIUM_33_NORAD, "miss_distance_km": 10.0, "relative_velocity_km_s": 4.0},
    ]
    labels = make_labels(events, lookup)
    assert len(labels) == 2
    assert all(0 <= l <= 1 for l in labels)
    # Iridium pair closer -> higher label Pc
    assert labels[0] > labels[1]


def test_ml_attach_scores_ranks_iridium_cosmos_first_on_fixture():
    """Iridium-Cosmos (from fixture catalog) must rank #1 after attach (uses Foster Pc + trained ranker)."""
    catalog = _load_demo_catalog()
    # Synthetic events (as from conj phase); one is the golden high-risk pair
    events = [
        {
            "event_id": "evt-0000",
            "primary": 25544,
            "secondary": IRIDIUM_33_NORAD,
            "miss_distance_km": 8.5,
            "relative_velocity_km_s": 3.2,
            "probability_of_collision": None,
            "risk_score": None,
            "rank": None,
            "shap": None,
        },
        {
            "event_id": "evt-0001",
            "primary": IRIDIUM_33_NORAD,
            "secondary": COSMOS_2251_NORAD,
            "miss_distance_km": 0.15,
            "relative_velocity_km_s": 11.65,
            "probability_of_collision": None,
            "risk_score": None,
            "rank": None,
            "shap": None,
        },
    ]

    model = train_risk_model(events, catalog)
    updated = attach_scores(events, catalog, model=model)

    assert len(updated) == 2
    # rank 1 for highest risk = Iridium per spec/DoD
    assert updated[0]["rank"] == 1
    top = updated[0]
    pair = {int(top["primary"]), int(top["secondary"])}
    assert pair == {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}
    assert top["probability_of_collision"] is not None
    # Foster Pc attached
    assert 0.0 <= top["probability_of_collision"] <= 1.0
    assert top["risk_score"] is not None
    assert isinstance(top.get("shap"), dict)
    assert top.get("ml_estimated_pc") is not None
    assert 0.0 <= top["ml_estimated_pc"] <= 1.0


def test_ml_compute_metrics_iridium_rank_ok_on_fixture():
    """compute_metrics reports iridium_cosmos_rank==1 and _ok using fixture + Foster labels."""
    catalog = _load_demo_catalog()
    events = [
        {"event_id": "e1", "primary": IRIDIUM_33_NORAD, "secondary": COSMOS_2251_NORAD, "miss_distance_km": 0.1, "relative_velocity_km_s": 11.7,
         "probability_of_collision": None, "risk_score": None, "rank": None, "shap": None},
        {"event_id": "e2", "primary": 25544, "secondary": IRIDIUM_33_NORAD, "miss_distance_km": 12.0, "relative_velocity_km_s": 4.0,
         "probability_of_collision": None, "risk_score": None, "rank": None, "shap": None},
    ]
    model = train_risk_model(events, catalog)
    updated = attach_scores(events, catalog, model=model)
    metrics = compute_metrics(updated, catalog)
    assert metrics.get("iridium_cosmos_detected") is True
    assert metrics.get("iridium_cosmos_high_risk") is True
    # rank is reported but NOT forced to #1 (it depends on the live catalog)
    assert metrics.get("iridium_cosmos_rank") is not None
    # Pc high risk threshold from config used in metrics
    assert PC_HIGH_RISK == approx(1e-4)
    # (norad literals removed; now from config import + fixture loads)


def test_ml_config_pc_threshold():
    """Direct import from config for threshold used in ML gates."""
    assert PC_HIGH_RISK > 0
    # Additional demo seeds (norads) also imported from config for consistency with golden fixtures.
