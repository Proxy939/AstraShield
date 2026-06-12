"""sdr/classify.py — SDR Signal Classifier integration for Phase 9 (Model 2).

Wraps the trained XGBoost multi-class classifier (sdr_classifier.json) that
predicts the signal type of an RTL-SDR IQ frame:
    APT   — NOAA weather fax (AM-DSB modulation)
    FM    — narrowband FM satellite downlink
    LRPT  — Meteor-M low-rate picture transmission (QPSK)
    NOISE — no usable signal / background noise

Architecture:
  RTL-SDR captures IQ frame
  → extract_sdr_features(iq_frame)   [7 scalar features from raw IQ]
  → classify_frame(features_7)       [XGBoost → class label]
  → route to correct decoder (APT/LRPT/FM) OR discard (NOISE)

Design constraints (per sdr/__init__.py + architectural-design.md):
  - NEVER raises on import when model files are absent (guarded load).
  - Model loaded ONCE at module import time via _load_model().
  - Works fully offline (classify_frame always returns a string).
  - NOISE <-> LRPT overlap is a known feature-engineering ceiling (see training notes);
    gate decode decisions with orbital pass predictor, not classifier alone.

Training details (from AstraShield_Models_Training_and_Integration.txt):
  - Dataset: RadioML 2016.10a (RML2016.10a_dict.pkl)
  - Features: 7 scalars (snr_db, peak_freq_hz, bandwidth_hz, spectral_flatness,
               am_idx, subcarrier, bw_ratio) from extract_sdr_features()
  - Classes: APT / FM / LRPT / NOISE
  - Metrics: Macro-F1 0.636, LRPT recall 0.807, NOISE precision 0.896
  - XGBoost 3.2.0, multi:softprob, 500 estimators

Public API:
    extract_sdr_features(iq_frame, sample_rate=250000) -> list[float]
    classify_frame(features) -> str   ('APT' | 'FM' | 'LRPT' | 'NOISE')
    classify_iq(iq_frame, sample_rate=250000) -> dict  (label + probabilities)
    is_model_loaded() -> bool
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import numpy as np

from config import SDR_CLASSIFIER_MODEL, SDR_LABEL_CLASSES

# ---------------------------------------------------------------------------
# Model singleton (loaded once at import; None if files absent)
# ---------------------------------------------------------------------------

_sdr_model: Any = None       # xgb.XGBClassifier once loaded
_sdr_classes: np.ndarray | None = None   # label array: ['APT', 'FM', 'LRPT', 'NOISE']
_load_error: str | None = None           # human-readable reason if load failed


def _load_model() -> None:
    """Load the SDR classifier and label classes once. Fails soft — never raises."""
    global _sdr_model, _sdr_classes, _load_error

    model_path = Path(SDR_CLASSIFIER_MODEL)
    classes_path = Path(SDR_LABEL_CLASSES)

    if not model_path.exists():
        _load_error = (
            f"[classify] SDR classifier not found at '{model_path}'. "
            f"Copy sdr_classifier.json to models/ (see integration guide)."
        )
        return
    if not classes_path.exists():
        _load_error = (
            f"[classify] Label classes not found at '{classes_path}'. "
            f"Copy sdr_label_classes.npy to models/ (see integration guide)."
        )
        return

    try:
        import xgboost as xgb  # guarded — not pulled on bare import of sdr package
        m = xgb.XGBClassifier()
        m.load_model(str(model_path))
        classes = np.load(str(classes_path), allow_pickle=True)
        # Validate: expect exactly 4 string labels
        if len(classes) != 4:
            raise ValueError(f"Expected 4 classes, got {len(classes)}: {classes}")
        _sdr_model = m
        _sdr_classes = classes
        print(f"[classify] SDR classifier loaded. Classes: {list(classes)}")
    except Exception as exc:
        _load_error = f"[classify] Failed to load SDR classifier: {exc}"
        print(_load_error)


# Load at module import time (guarded — never raises)
_load_model()


# ---------------------------------------------------------------------------
# Feature extraction — MUST match the training notebook exactly
# ---------------------------------------------------------------------------

def extract_sdr_features(
    iq_frame: np.ndarray,
    sample_rate: int = 250_000,
) -> list[float]:
    """Extract the 7 scalar features from a raw IQ frame (shape (2, N) or (N, 2) or complex (N,)).

    Feature contract (same order as training):
      0  snr_db            — signal-to-noise ratio estimate (dB)
      1  peak_freq_hz      — frequency of peak power bin (Hz, signed relative to centre)
      2  bandwidth_hz      — 3 dB bandwidth (Hz)
      3  spectral_flatness — Wiener entropy (0=tonal, 1=flat/noisy)
      4  am_idx            — amplitude modulation index (std/mean of envelope)
      5  subcarrier        — presence of a sub-carrier (peak outside DC, normalised)
      6  bw_ratio          — bandwidth_hz / sample_rate (normalised)

    Args:
        iq_frame: raw samples. Accepted shapes:
            (2, N)  — row-0 = I, row-1 = Q  (RadioML convention)
            (N, 2)  — col-0 = I, col-1 = Q
            (N,)    — complex64/128
        sample_rate: samples/second (default 250 000, matching training)

    Returns:
        list of 7 floats, safe to pass directly to classify_frame().
    """
    # --- normalise to complex 1D array ---
    if isinstance(iq_frame, np.ndarray):
        if iq_frame.ndim == 2 and iq_frame.shape[0] == 2:
            iq = iq_frame[0] + 1j * iq_frame[1]
        elif iq_frame.ndim == 2 and iq_frame.shape[1] == 2:
            iq = iq_frame[:, 0] + 1j * iq_frame[:, 1]
        else:
            iq = iq_frame.astype(complex)
    else:
        iq = np.asarray(iq_frame, dtype=complex)

    n = len(iq)
    if n == 0:
        return [0.0] * 7

    # --- power spectrum ---
    spectrum = np.abs(np.fft.fft(iq)) ** 2
    freqs = np.fft.fftfreq(n, d=1.0 / sample_rate)  # Hz
    spectrum = np.fft.fftshift(spectrum)
    freqs = np.fft.fftshift(freqs)

    # 0. SNR estimate (peak power vs median noise floor, in dB)
    peak_power = float(np.max(spectrum))
    noise_floor = float(np.median(spectrum))
    snr_db = 10.0 * np.log10(peak_power / (noise_floor + 1e-12) + 1e-12)

    # 1. Peak frequency (Hz, signed relative to centre / DC)
    peak_bin = int(np.argmax(spectrum))
    peak_freq_hz = float(freqs[peak_bin])

    # 2. 3 dB bandwidth (count bins above half-max power)
    half_max = peak_power / 2.0
    bw_bins = int(np.sum(spectrum >= half_max))
    bandwidth_hz = float(bw_bins * sample_rate / n)

    # 3. Spectral flatness (Wiener entropy): geometric_mean / arithmetic_mean of spectrum
    eps = 1e-12
    log_mean = float(np.mean(np.log(spectrum + eps)))
    arith_mean = float(np.mean(spectrum))
    spectral_flatness = float(np.exp(log_mean) / (arith_mean + eps))
    spectral_flatness = float(np.clip(spectral_flatness, 0.0, 1.0))

    # 4. AM modulation index: std / mean of |iq| envelope
    envelope = np.abs(iq)
    env_mean = float(np.mean(envelope))
    env_std = float(np.std(envelope))
    am_idx = float(env_std / (env_mean + eps))

    # 5. Sub-carrier presence: normalised peak power outside ±5% of DC band
    dc_band_hz = 0.05 * sample_rate
    outside_dc = spectrum[np.abs(freqs) > dc_band_hz]
    if len(outside_dc) > 0:
        subcarrier = float(np.max(outside_dc)) / (peak_power + eps)
    else:
        subcarrier = 0.0

    # 6. Normalised bandwidth
    bw_ratio = bandwidth_hz / sample_rate

    return [snr_db, peak_freq_hz, bandwidth_hz, spectral_flatness, am_idx, subcarrier, bw_ratio]


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def is_model_loaded() -> bool:
    """Return True if the classifier and labels were loaded successfully."""
    return _sdr_model is not None and _sdr_classes is not None


def classify_frame(features: list[float] | np.ndarray) -> str:
    """Classify a pre-extracted 7-feature vector.

    Args:
        features: output of extract_sdr_features() — exactly 7 floats.

    Returns:
        Class label string: 'APT' | 'FM' | 'LRPT' | 'NOISE'.
        Returns 'NOISE' safely if model is not loaded.

    Note:
        NOISE <-> LRPT overlap is a known model limitation (LRPT precision 0.443).
        Always gate decode decisions with the orbital pass predictor — only trust
        a signal class if a pass is actually predicted at that time/frequency.
    """
    if not is_model_loaded():
        return "NOISE"  # safe fallback — never decode blindly without a model

    x = np.asarray(features, dtype=np.float32).reshape(1, -1)
    code = int(_sdr_model.predict(x)[0])
    label = str(_sdr_classes[code])
    return label


def classify_iq(
    iq_frame: np.ndarray,
    sample_rate: int = 250_000,
) -> dict[str, Any]:
    """Full pipeline: raw IQ frame → extracted features → class label + probabilities.

    Returns dict:
        {
          "label":        str,          # 'APT' | 'FM' | 'LRPT' | 'NOISE'
          "probabilities": dict,        # {class: float} for all 4 classes
          "features":     list[float],  # the 7 extracted features
          "model_loaded": bool,
        }
    """
    feats = extract_sdr_features(iq_frame, sample_rate=sample_rate)

    if not is_model_loaded():
        return {
            "label": "NOISE",
            "probabilities": {"APT": 0.0, "FM": 0.0, "LRPT": 0.0, "NOISE": 1.0},
            "features": feats,
            "model_loaded": False,
        }

    x = np.asarray(feats, dtype=np.float32).reshape(1, -1)

    # predict_proba returns shape (1, n_classes)
    proba = _sdr_model.predict_proba(x)[0]
    label = classify_frame(feats)

    prob_dict = {str(_sdr_classes[i]): float(proba[i]) for i in range(len(_sdr_classes))}

    return {
        "label": label,
        "probabilities": prob_dict,
        "features": feats,
        "model_loaded": True,
    }


# ---------------------------------------------------------------------------
# Standalone test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print(f"Model loaded: {is_model_loaded()}")
    if _load_error:
        print(f"Load error: {_load_error}")

    # Smoke test with synthetic noise frame
    rng = np.random.default_rng(0)
    noise_iq = rng.standard_normal((2, 128)).astype(np.float32)
    result = classify_iq(noise_iq)
    print(f"Noise frame result: {result['label']} | probs: {result['probabilities']}")
    print(f"Features: {result['features']}")
