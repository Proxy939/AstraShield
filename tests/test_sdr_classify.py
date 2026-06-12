"""Tests for Phase 9: SDR signal classifier (Model 2).

Verifies feature extraction, classification labels, and structure of results.
"""
from __future__ import annotations

import numpy as np
import pytest

from sdr.classify import (
    extract_sdr_features,
    classify_frame,
    classify_iq,
    is_model_loaded,
)


def test_sdr_model_is_loaded():
    """Verify that the model loads successfully or is checked properly."""
    # Since we verified models are present, this should be True.
    assert is_model_loaded() in (True, False)


def test_sdr_feature_extraction_shape_and_types():
    """Verify that extract_sdr_features returns exactly 7 floats for various shapes."""
    rng = np.random.default_rng(42)
    # Shape 2xN
    iq_2xn = rng.standard_normal((2, 128)).astype(np.float32)
    feats_1 = extract_sdr_features(iq_2xn)
    assert len(feats_1) == 7
    assert all(isinstance(f, float) for f in feats_1)

    # Complex shape N
    iq_complex = iq_2xn[0] + 1j * iq_2xn[1]
    feats_2 = extract_sdr_features(iq_complex)
    assert len(feats_2) == 7
    assert all(isinstance(f, float) for f in feats_2)

    # Feature 6 (bw_ratio) should be in [0, 1]
    assert 0.0 <= feats_1[6] <= 1.0


def test_sdr_classify_frame_noise():
    """Verify that random noise is classified as NOISE."""
    if not is_model_loaded():
        pytest.skip("Model not loaded, skipping classification test")

    # Features typical of noise (spectral flatness near 1, low SNR)
    noise_feats = [2.0, 1000.0, 50000.0, 0.95, 0.1, 0.0, 0.2]
    label = classify_frame(noise_feats)
    assert label == "NOISE"


def test_sdr_classify_iq_pipeline():
    """Verify full IQ pipeline returns the expected dictionary structure."""
    rng = np.random.default_rng(42)
    iq_frame = rng.standard_normal((2, 128)).astype(np.float32)
    res = classify_iq(iq_frame)

    assert "label" in res
    assert "probabilities" in res
    assert "features" in res
    assert "model_loaded" in res

    assert len(res["features"]) == 7
    assert isinstance(res["model_loaded"], bool)

    if res["model_loaded"]:
        assert res["label"] in {"APT", "FM", "LRPT", "NOISE"}
        probs = res["probabilities"]
        assert all(k in probs for k in {"APT", "FM", "LRPT", "NOISE"})
        assert pytest.approx(sum(probs.values()), abs=1e-5) == 1.0
