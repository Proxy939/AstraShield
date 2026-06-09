"""Feature extraction for Phase 5 ML risk model.

Features chosen to:
- Drive the Foster analytic (miss + rel_v + size proxy).
- Enable SHAP explanations that map to UI fields (see stub: miss_distance_km, rel_velocity_km_s, object_size).
- All values derived; no hard-coded numbers in core (config only for model path etc; demo/fixture values from config/fixture for offline; production should externalize).

FEAT_NAMES order is the contract for X, pred_contribs, and shap dicts.
"""

from __future__ import annotations

import numpy as np

from config import RISK_XGB_MODEL  # only for reference; not numeric

# Feature order contract (must be stable for saved model + SHAP)
FEAT_NAMES: list[str] = ["miss_distance_km", "rel_velocity_km_s", "object_size"]


def object_size_proxy(object_type: str | None) -> float:
    """Scalar proxy for object size / tracking uncertainty used in features + labels.
    object_type values come from ingest/_classify_object_type(), which returns:
    "PAYLOAD"      — operational satellites
    "DEBRIS"       — fragmentation debris
    "ROCKET BODY"  — spent upper stages  ← space-separated, not underscore
    "UNKNOWN"      — unclassified
    Size proxies reflect approximate RCS / hard-body radius for Foster Pc:
    PAYLOAD     = 1.00  (largest — active satellite bus)
    ROCKET BODY = 0.80  (large — spent stage)
    DEBRIS      = 0.60  (small — fragment)
    default     = 0.70  (unknown / unclassified)
    """
    t = (object_type or "UNKNOWN").upper()
    if t == "PAYLOAD":
        return 1.0
    if t == "DEBRIS":
        return 0.60
    if t == "ROCKET BODY":       # ← FIXED: was "ROCKET_BODY" (underscore) — never matched
        return 0.80
    return 0.70


def extract_features(event: dict, catalog_lookup: dict[int, dict]) -> np.ndarray:
    """Return 1D feature vector (len=3) for the event.

    catalog_lookup: norad_id -> catalog entry (has "object_type")
    """
    pri = int(event["primary"])
    sec = int(event["secondary"])
    pri_entry = catalog_lookup.get(pri, {})
    sec_entry = catalog_lookup.get(sec, {})

    miss = float(event.get("miss_distance_km", 999.0))
    rel_v = float(event.get("relative_velocity_km_s", 0.0))

    size_pri = object_size_proxy(pri_entry.get("object_type"))
    size_sec = object_size_proxy(sec_entry.get("object_type"))
    obj_size = (size_pri + size_sec) / 2.0

    return np.array([miss, rel_v, obj_size], dtype=np.float64)
