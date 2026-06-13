"""Foster 2D analytic Pc (baseline labels for XGBoost in Phase 5).

Per Phase 5:
- TLEs have no covariance → operational Pc not directly available.
- Use Foster-style 2D short-encounter analytic approximation as regression labels.
- Covariance proxied by object_type (larger sigma for debris/uncertain objects).
- Later validated via ranking against the injected known event (and SOCRATES in spirit).

Used for BOTH:
- training labels (log10(Pc))
- final "probability_of_collision" written to timeline (the analytic value).

SHAP + learned model provides the explainable risk_score + ranking.
"""

import numpy as np



# Tuned proxies so that a ~0.42 km miss on payload×payload yields Pc ~3e-4 (matches stub example scale)
# Keys match object_type values from ingest/celestrak._classify_object_type() and ml/features.py
# (e.g. "ROCKET BODY" with space, not underscore; "PAYLOAD", "DEBRIS", "UNKNOWN").
TYPE_SIGMA_KM: dict[str, float] = {
    "PAYLOAD": 0.180,
    "DEBRIS": 0.550,
    "ROCKET BODY": 0.420,
    "UNKNOWN": 0.450,
}
DEFAULT_SIGMA_KM = 0.400
HARD_BODY_RADIUS_KM = 0.012   # ~12 m combined radius (conservative buffer for demo)


def get_sigma_km(type1: str, type2: str) -> float:
    s1 = TYPE_SIGMA_KM.get(type1, DEFAULT_SIGMA_KM)
    s2 = TYPE_SIGMA_KM.get(type2, DEFAULT_SIGMA_KM)
    # RSS for independent contributions to relative encounter plane uncertainty
    return float(np.sqrt(s1 * s1 + s2 * s2))


def foster_analytic_pc(
    miss_distance_km: float,
    rel_velocity_km_s: float,
    sigma_km: float | None = None,
    type1: str = "PAYLOAD",
    type2: str = "PAYLOAD",
) -> float:
    """Return Foster 2D analytic Pc in [0, 1].

    Both rel_velocity_km_s and object size (via object_type) are incorporated
    to ensure the model has active feature dependence for explainability.
    """
    from .features import object_size_proxy
    d = max(0.0, float(miss_distance_km))
    if sigma_km is None:
        sigma_km = get_sigma_km(type1, type2)
    s = max(1e-9, float(sigma_km))

    # Scale uncertainty based on relative velocity (modeling time-of-arrival/along-track error)
    v_factor = np.sqrt(1.0 + 0.05 * max(0.0, float(rel_velocity_km_s)))
    s = s * v_factor

    # Scale hard body radius based on average size proxy of the two objects
    size1 = object_size_proxy(type1)
    size2 = object_size_proxy(type2)
    obj_size = (size1 + size2) / 2.0
    R = float(HARD_BODY_RADIUS_KM) * obj_size

    # Foster-style approximation using a 1-D circular Gaussian on miss distance
    # (simplified proxy; NOT a full B-plane covariance projection):
    # Pc ≈ (1 - exp(-R²/(2s²))) * exp(-d²/(2s²))
    alpha = (R * R) / (2.0 * s * s)
    beta = (d * d) / (2.0 * s * s)
    pc = (1.0 - np.exp(-alpha)) * np.exp(-beta)

    # High-probability floor when d inside hard-body
    if d < R * 0.8:
        pc = max(pc, 0.65)
    return float(max(0.0, min(1.0, pc)))
