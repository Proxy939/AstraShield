"""Label generation (Foster analytic Pc) for Phase 5 supervised training.

Labels are the analytic Pc; model is trained to regress log10(Pc).
At scoring time we also emit the analytic value as probability_of_collision
(so UI and Phase 6 have a physics number) while risk_score + rank + shap come from the ML.
"""

from __future__ import annotations

import numpy as np

from .baseline_pc import foster_analytic_pc
from .features import object_size_proxy


def get_type_for_norad(norad: int, catalog_lookup: dict[int, dict]) -> str:
    entry = catalog_lookup.get(int(norad), {})
    return entry.get("object_type", "UNKNOWN")


def compute_label(event: dict, catalog_lookup: dict[int, dict]) -> float:
    """Analytic Pc label for one event."""
    pri = int(event["primary"])
    sec = int(event["secondary"])
    t1 = get_type_for_norad(pri, catalog_lookup)
    t2 = get_type_for_norad(sec, catalog_lookup)
    miss = float(event.get("miss_distance_km", 999.0))
    rel_v = float(event.get("relative_velocity_km_s", 0.0))
    return foster_analytic_pc(miss, rel_v, type1=t1, type2=t2)


def make_labels(events: list[dict], catalog_lookup: dict[int, dict]) -> np.ndarray:
    """Vector of labels for a batch of events."""
    return np.asarray([compute_label(e, catalog_lookup) for e in events], dtype=np.float64)
