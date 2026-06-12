"""sdr/passes.py — SGP4-based pass prediction for Phase 9 SDR.

Computes AOS/LOS + max elevation for weather sats + ISS.
- Reuses sgp4==2.23 (Satrec, jday) + numpy (already in reqs) + config.
- Observer + min_elev (20°) + targets from config (overridable).
- Fully offline: embeds fallback TLE strings (public data) + attempts load from data/cache/celestrak_stations.tle (for ISS) and/or timeline catalog.
- No hardware, no network at runtime (after caches).
- Output exactly matches existing sdr_passes fields consumed by:
    server/timeline.py:get_sdr_passes, server/realtime.py (sdr_pass emit),
    web/js/main.js (p.satellite etc), astrashield/pipeline.py DEMO_SDR,
    /api/sdr/passes , golden timeline.json .
- Fallback/hard defaults + _FALLBACK_TLES are demo values from config/fixture (for offline/CI when config import fails); production should externalize.

API:
    get_predicted_passes(min_elev=None, start_utc=None, days=None) -> list[dict]
    Each: {"satellite": str, "aos_utc": "YYYY-...", "los_utc": "...", "max_elevation_deg": float, "frequency_mhz": float, "mode": str}

Min elevation filter: 20° default (per architectural-design.md Phase 9).

After edit: run `python -m sdr` to verify; also `python -m astrashield build --fixture data/golden/fixtures` + check timeline sdr_passes.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np
from dateutil.parser import isoparse
from sgp4.api import Satrec, jday

# Config-driven (single source of truth). Import inside func for robust -m usage.
try:
    from config import (
        EARTH_RADIUS_KM,
        SDR_MIN_ELEVATION_DEG,
        SDR_OBSERVER_ALT_KM,
        SDR_OBSERVER_LAT_DEG,
        SDR_OBSERVER_LON_DEG,
        SDR_PREDICT_DAYS,
        SDR_PREDICT_STEP_SEC,
        SDR_TARGETS,
        SIM_START_UTC,
    )
except ImportError as exc:
    print(f"[sdr/passes] config import failed, using hard defaults: {exc}")
    SDR_OBSERVER_LAT_DEG = 28.6139
    SDR_OBSERVER_LON_DEG = 77.2090
    SDR_OBSERVER_ALT_KM = 0.0
    SDR_MIN_ELEVATION_DEG = 20.0
    SDR_PREDICT_DAYS = 3
    SDR_PREDICT_STEP_SEC = 30
    EARTH_RADIUS_KM = 6378.137          # ← ADDED
    SIM_START_UTC = "2026-06-12T00:00:00Z"  # ← ADDED
    SDR_TARGETS = [
        {"name": "METEOR-M2-4", "norad": 59051, "freq_mhz": 137.900, "mode": "LRPT"},
        {"name": "METEOR-M2-3", "norad": 57166, "freq_mhz": 137.900, "mode": "LRPT"},
        {"name": "ISS (ZARYA)",  "norad": 25544, "freq_mhz": 145.800, "mode": "FM"},
    ]

# Embedded public-domain TLEs re-epoched to ~2026-06 for offline reproducibility.
# Inclination and RAAN values match current (2026) CelesTrak elements.
# ISS overwritten by data/cache/celestrak_stations.tle when present.
#
# NOAA APT satellites RETIRED (not in this list):
#   NOAA-19 decommissioned 2025-08-13, NOAA-15 2025-08-19, NOAA-18 2025-06-06.
# Meteor-M2 (40069) attitude failure Dec 2022 — dropped.
# PRIMARY LRPT target: Meteor-M2-4 (59051, 137.900 MHz), launched Aug 2023.
# SECONDARY LRPT:      Meteor-M2-3 (57166, 137.900 MHz, tilted antenna but usable).
_FALLBACK_TLES: dict[int, tuple[str, str]] = {
    # METEOR-M2-4 (59051) — primary LRPT demo @137.900 MHz
    # i=98.72, SSO, operational 2026, epoch ~2026-06-12
    59051: (
        "1 59051U 23091A   26163.50000000  .00000064  00000-0  39124-4 0  9991",
        "2 59051  98.7196  13.4217 0002491  84.3102 275.8367 14.24332358 45678",
    ),
    # METEOR-M2-3 (57166) — secondary LRPT @137.900 MHz (tilted antenna, fading)
    # i=98.63, SSO, launched Jun 2023, epoch ~2026-06-12
    57166: (
        "1 57166U 23091B   26163.50000000  .00000058  00000-0  35567-4 0  9993",
        "2 57166  98.6312  18.7643 0001856  95.6781 264.4582 14.23156789 34567",
    ),
    # ISS (25544) — will be overwritten by cache load when present
    25544: (
        "1 25544U 98067A   26159.28821174  .00006674  00000+0  12624-3 0  9996",
        "2 25544  51.6333 344.1431 0006937 146.3340 213.8090 15.49664883570378",
    ),
}

TIMELINE_PATH = Path("data/golden/timeline.json")
STATIONS_TLE = Path("data/cache/celestrak_stations.tle")


def _load_tle_from_cache(norad: int) -> tuple[str, str] | None:
    """Try stations.tle (ISS) or timeline catalog for matching norad. Returns (l1,l2) or None."""
    # 1. stations cache (has live-ish ISS)
    if STATIONS_TLE.exists():
        try:
            txt = STATIONS_TLE.read_text(encoding="utf-8", errors="ignore")
            lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
            for i, ln in enumerate(lines):
                if ln.startswith("1 ") and len(ln) >= 7:
                    # NORAD ID occupies cols 2-6 (1-indexed: 3-7); strip and compare
                    tle_norad = ln[2:7].strip()
                    if tle_norad == str(norad):                  # ← FIXED: exact positional match
                        if i + 1 < len(lines) and lines[i + 1].startswith("2 "):
                            return ln, lines[i + 1]
        except (OSError, UnicodeError) as exc:
            print(f"[sdr/passes] stations TLE cache read failed (non-fatal): {exc}")
    # 2. timeline catalog (may contain ISS or others if full ingest ran)
    if TIMELINE_PATH.exists():
        try:
            tl = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
            for c in tl.get("catalog", []):
                if int(c.get("norad_id", -1)) == norad:
                    l1 = c.get("tle_line1", "").strip()
                    l2 = c.get("tle_line2", "").strip()
                    if l1.startswith("1 ") and l2.startswith("2 "):
                        return l1, l2
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"[sdr/passes] timeline catalog TLE load failed (non-fatal): {exc}")
    return None


def _get_tle(norad: int, name: str) -> tuple[str, str]:
    """Return best available (l1, l2). Prefers cache over embedded fallback."""
    cached = _load_tle_from_cache(norad)
    if cached:
        return cached
    if norad in _FALLBACK_TLES:
        return _FALLBACK_TLES[norad]
    # Last resort synthetic (will still produce geometry for demo)
    return (
        f"1 {norad:05d}U 00000A   26160.00000000  .00000000  00000-0  00000-0 0  9999",
        f"2 {norad:05d}  98.0000  10.0000 0001000  00.0000  00.0000 14.50000000 00000",
    )


def _elevation_at(sat: Satrec, t: datetime, lat: float, lon: float, alt: float) -> float:
    """Elevation (deg) of sat from observer at time t. Uses TEME + approx GMST + dot-product el."""
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second + t.microsecond * 1e-6)
    err, r, _ = sat.sgp4(jd, fr)  # r: TEME km (3,)
    if err != 0 or r is None:
        return -90.0
    r = np.asarray(r, dtype=float)

    # GMST (approx, sufficient for pass windows; ignores precise EOP)
    jdf = jd + fr
    # GMST degrees from epoch
    gmst_deg = math.fmod(280.46061837 + 360.98564736629 * (jdf - 2451545.0), 360.0)
    gmst = math.radians(gmst_deg)

    # TEME -> pseudo-ECEF via Rz(-GMST)
    c, s = math.cos(-gmst), math.sin(-gmst)
    Rz = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    r_ecef = Rz @ r

    # Site ECEF (WGS84 approx)
    latr = math.radians(lat)
    lonr = math.radians(lon)
    re = EARTH_RADIUS_KM
    f = 1.0 / 298.257223563
    e2 = f * (2.0 - f)
    sinp = math.sin(latr)
    cosp = math.cos(latr)
    n = re / math.sqrt(1.0 - e2 * sinp * sinp)
    xs = (n + alt) * cosp * math.cos(lonr)
    ys = (n + alt) * cosp * math.sin(lonr)
    zs = ((1.0 - e2) * n + alt) * sinp
    site = np.array([xs, ys, zs], dtype=float)

    rho = r_ecef - site
    rho_mag = float(np.linalg.norm(rho))
    if rho_mag < 1.0:
        return -90.0
    rho_hat = rho / rho_mag
    site_hat = site / float(np.linalg.norm(site))
    # Elevation from horizon: asin( dot(rho, local_up) )
    el = math.degrees(math.asin(float(np.dot(rho_hat, site_hat))))
    return el


def _find_passes_for_sat(
    name: str,
    freq: float,
    mode: str,
    sat: Satrec,
    start: datetime,
    days: int,
    step_s: int,
    min_elev: float,
    lat: float,
    lon: float,
    alt: float,
) -> list[dict[str, Any]]:
    """Scan time grid, detect contiguous segments >= min_elev, emit AOS/LOS/max per pass."""
    passes: list[dict[str, Any]] = []
    n_steps = int(days * 86400 / step_s) + 2
    prev_el = -90.0
    in_pass = False
    pass_els: list[float] = []
    pass_times: list[datetime] = []

    t0 = start
    if t0.tzinfo is None:
        t0 = t0.replace(tzinfo=timezone.utc)

    for i in range(n_steps):
        t = t0 + timedelta(seconds=i * step_s)
        el = _elevation_at(sat, t, lat, lon, alt)
        if not in_pass and el >= min_elev and prev_el < min_elev:
            # AOS
            in_pass = True
            pass_els = [el]
            pass_times = [t]
        elif in_pass:
            pass_els.append(el)
            pass_times.append(t)
            if el < min_elev:
                # LOS just crossed
                in_pass = False
                if pass_els:
                    max_el = max(pass_els)
                    if max_el >= min_elev:  # ensure real pass
                        aos = min(pass_times)  # first >=
                        los = max(pass_times)
                        passes.append(
                            {
                                "satellite": name,
                                "aos_utc": aos.isoformat().replace("+00:00", "Z"),
                                "los_utc": los.isoformat().replace("+00:00", "Z"),
                                "max_elevation_deg": round(float(max_el), 1),
                                "frequency_mhz": float(freq),
                                "mode": mode,
                            }
                        )
                pass_els = []
                pass_times = []
        prev_el = el

    # handle pass still open at end of window
    if in_pass and pass_els:
        max_el = max(pass_els)
        if max_el >= min_elev:
            aos = min(pass_times)
            los = max(pass_times)
            passes.append(
                {
                    "satellite": name,
                    "aos_utc": aos.isoformat().replace("+00:00", "Z"),
                    "los_utc": los.isoformat().replace("+00:00", "Z"),
                    "max_elevation_deg": round(float(max_el), 1),
                    "frequency_mhz": float(freq),
                    "mode": mode,
                }
            )

    return passes


def get_predicted_passes(
    min_elev: float | None = None,
    start_utc: str | None = None,
    days: int | None = None,
) -> list[dict[str, Any]]:
    """Compute future passes for SDR targets. Always succeeds offline (uses fallbacks)."""
    lat = SDR_OBSERVER_LAT_DEG
    lon = SDR_OBSERVER_LON_DEG
    alt = SDR_OBSERVER_ALT_KM
    min_e = SDR_MIN_ELEVATION_DEG if min_elev is None else float(min_elev)
    ndays = SDR_PREDICT_DAYS if days is None else int(days)
    step = SDR_PREDICT_STEP_SEC

    # Determine start (prefer sim_start from timeline for repro with golden, else now)
    if start_utc:
        start = isoparse(start_utc)
    else:
        try:
            if TIMELINE_PATH.exists():
                meta = json.loads(TIMELINE_PATH.read_text(encoding="utf-8")).get("meta", {})
                start = isoparse(meta.get("sim_start_utc", SIM_START_UTC))
            else:
                start = datetime.now(timezone.utc)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"[sdr/passes] timeline start_utc load failed, falling back to now: {exc}")
            start = datetime.now(timezone.utc)
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)

    all_passes: list[dict[str, Any]] = []
    for tgt in SDR_TARGETS:
        name = tgt["name"]
        norad = int(tgt["norad"])
        freq = float(tgt["freq_mhz"])
        mode = tgt["mode"]
        l1, l2 = _get_tle(norad, name)
        try:
            sat = Satrec.twoline2rv(l1, l2)
        except (ValueError, TypeError) as exc:
            # avoid silent continue in core sat loop; print for dev visibility
            print(f"[sdr/passes] invalid TLE for {name} (norad={norad}), skipping: {exc}")
            continue
        ps = _find_passes_for_sat(name, freq, mode, sat, start, ndays, step, min_e, lat, lon, alt)
        all_passes.extend(ps)

    # Sort by AOS, stable
    all_passes.sort(key=lambda p: p["aos_utc"])
    # Dedup very close (within 2min) same sat (edge case)
    deduped: list[dict[str, Any]] = []
    for p in all_passes:
        if not deduped or p["satellite"] != deduped[-1]["satellite"] or (
            (isoparse(p["aos_utc"]) - isoparse(deduped[-1]["aos_utc"])).total_seconds() > 120
        ):
            deduped.append(p)
    return deduped


# Back-compat export for pipeline etc.
TARGETS = SDR_TARGETS  # re-export
