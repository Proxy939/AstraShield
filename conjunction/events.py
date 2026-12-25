"""Event construction, time mapping, deduplication for conjunctions.

Produces events matching the golden timeline.json schema (§2):
- event_id, primary/secondary (norad ints), tca_utc (ISO Z), miss_distance_km, relative_velocity_km_s
- (Pc, risk, rank, shap left as null/None; filled by Phase 5)
"""

from __future__ import annotations


from datetime import datetime, timedelta, timezone

from config import PROPAGATION_STEP_SECONDS


def time_idx_to_utc(
    sim_start_utc: str, step_seconds: int, idx: int, offset_sec: float
) -> str:
    """Map discrete time index + sub-step offset (seconds) to ISO-8601 UTC Z string."""
    if sim_start_utc.endswith("Z"):
        start_str = sim_start_utc[:-1] + "+00:00"
    else:
        start_str = sim_start_utc
    base = datetime.fromisoformat(start_str)
    if base.tzinfo is None:
        base = base.replace(tzinfo=timezone.utc)
    else:
        base = base.astimezone(timezone.utc)
    total_seconds = idx * step_seconds + float(offset_sec)
    t = base + timedelta(seconds=total_seconds)
    # ensure Z
    iso = t.isoformat()
    if iso.endswith("+00:00"):
        iso = iso[:-6] + "Z"
    elif not iso.endswith("Z"):
        iso = iso + "Z"
    return iso


def build_event(
    primary_norad: int,
    secondary_norad: int,
    tca_utc: str,
    miss_km: float,
    rel_vel_km_s: float,
    event_idx: int,
) -> dict:
    """Create a skeleton event record (per frozen schema)."""
    return {
        "event_id": f"evt-{event_idx:04d}",
        "primary": int(primary_norad),
        "secondary": int(secondary_norad),
        "tca_utc": tca_utc,
        "miss_distance_km": round(float(miss_km), 6),
        "relative_velocity_km_s": round(float(rel_vel_km_s), 6),
        "probability_of_collision": None,
        "risk_score": None,
        "rank": None,
        "shap": None,
    }


def dedup_and_filter_events(
    cpa_results: list[tuple[int, int, int, float, float, float]],
    norads: list[int],
    sim_start: str,
    step_s: int | None = None,
) -> list[dict]:
    """From refined CPAs [(i, j, t_idx, t_star, d, v), ...] produce unique-per-pair events.

    - Dedup per unordered pair (i<j in catalog index): keep the one with smallest miss.
    - Map indices -> norad ids (order from timeline catalog must match array rows).
    - Build events sorted by increasing miss (arbitrary; rank later by ML).
    """
    if step_s is None:
        step_s = PROPAGATION_STEP_SECONDS

    # key=(min_idx, max_idx) -> best (d, payload)
    pair_to_best: dict[tuple[int, int], tuple[float, tuple]] = {}
    for i, j, t_idx, t_star, d, v in cpa_results:
        key = (min(i, j), max(i, j))
        if key not in pair_to_best or d < pair_to_best[key][0]:
            pair_to_best[key] = (d, (i, j, t_idx, t_star, d, v))

    events: list[dict] = []
    # stable sort by miss distance asc for initial order
    sorted_pairs = sorted(pair_to_best.items(), key=lambda kv: kv[1][0])
    for ev_idx, (_key, (_d, payload)) in enumerate(sorted_pairs):
        i, j, t_idx, t_star, d, v = payload
        pri_norad = norads[i]
        sec_norad = norads[j]
        tca = time_idx_to_utc(sim_start, step_s, t_idx, t_star)
        ev = build_event(pri_norad, sec_norad, tca, d, v, ev_idx)
        events.append(ev)
    return events
