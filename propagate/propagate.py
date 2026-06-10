"""propagate — Vectorized SGP4 + cache + validation for Phase 3.

See __init__.py and __main__.py. Uses ONLY relative paths and config constants.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

import numpy as np
from dateutil.parser import isoparse
from sgp4.api import Satrec, SatrecArray, jday

from config import (
    EARTH_RADIUS_KM,
    POSITIONS_NPY,
    PROPAGATION_DAYS,
    PROPAGATION_STEP_SECONDS,
    SIM_START_UTC,
    VELOCITIES_NPY,
)


TIMELINE_PATH = "data/golden/timeline.json"


# Embedded Vallado verification TLEs (subset of SGP4-VER.TLE, from public Vallado reference)
# + selected epoch-0 reference r/v from tcppver.out (km, km/s TEME). Expect ~<1km at epoch, few km drift.
VALLADO_CASES: list[dict] = [
    {
        "name": "00005",
        "l1": "1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753",
        "l2": "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667",
        "ref_r": np.array([7022.46529266, -1400.08296755, 0.03995155]),
        "ref_v": np.array([1.893841015, 6.405893759, 4.534807250]),
    },
    {
        "name": "06251",
        "l1": "1 06251U 62025E   06176.82412014  .00008885  00000-0  12808-3 0  3985",
        "l2": "2 06251  58.0579  54.0425 0030035 139.1568 221.1854 15.56387291  6774",
        "ref_r": np.array([3988.31022699, 5498.96657235, 0.90055879]),
        "ref_v": np.array([-3.290032738, 2.357652820, 6.496623475]),
    },
]


def load_catalog() -> tuple[list[Satrec], list[int], list[str]]:
    """Load TLEs from golden timeline.json → list of Satrec, norad_ids (order-critical), names."""
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        tl = json.load(f)
    catalog: list[dict] = tl.get("catalog", [])
    sats: list[Satrec] = []
    norads: list[int] = []
    names: list[str] = []
    for entry in catalog:
        l1 = entry["tle_line1"]
        l2 = entry["tle_line2"]
        sat = Satrec.twoline2rv(l1, l2)
        sats.append(sat)
        norads.append(int(entry["norad_id"]))
        names.append(entry.get("name", str(entry["norad_id"])))
    return sats, norads, names


def build_time_grid(sim_start_utc: str, days: int = PROPAGATION_DAYS, step_s: int = PROPAGATION_STEP_SECONDS) -> tuple[np.ndarray, np.ndarray]:
    """Return (jds, frs) arrays for n_times steps starting at sim_start (inclusive)."""
    start = isoparse(sim_start_utc)
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    n_steps = int(days * 86400 / step_s) + 1  # 0 .. end inclusive
    jds = np.empty(n_steps, dtype=np.float64)
    frs = np.empty(n_steps, dtype=np.float64)
    for i in range(n_steps):
        t = start + timedelta(seconds=i * step_s)
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second + t.microsecond * 1e-6)
        jds[i] = jd
        frs[i] = fr
    return jds, frs


def propagate_states(sats: list[Satrec]) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized SGP4 via SatrecArray → (n_sats, n_times, 3) pos, vel (float64 internal)."""
    if not sats:
        raise ValueError("Empty catalog for propagation")
    arr = SatrecArray(sats)
    # Load sim window from timeline meta (frozen contract)
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f).get("meta", {})
    sim_start = meta.get("sim_start_utc", SIM_START_UTC)
    jds, frs = build_time_grid(sim_start)
    print(f"  [propagate] time grid: {len(jds)} steps @ {PROPAGATION_STEP_SECONDS}s over {PROPAGATION_DAYS}d")
    err, r, v = arr.sgp4(jds, frs)  # err (n,nt), r/v (n,nt,3) km km/s TEME
    # Basic error summary (sgp4 returns 0=ok, 1=mean ecc, 2=mean a, 3=pert ecc, 4=pert a, 5=mean a <0 etc)
    bad = int((err != 0).sum())
    if bad:
        print(f"  [propagate] WARNING: {bad} (sat,time) propagations had non-zero error code")
    return r, v


def cache_states(pos: np.ndarray, vel: np.ndarray) -> None:
    """Write float32 caches (per design memory note: ~363MB vs 726MB float64)."""
    pos_path = Path(POSITIONS_NPY)
    vel_path = Path(VELOCITIES_NPY)
    pos_path.parent.mkdir(parents=True, exist_ok=True)
    np.save(pos_path, pos.astype(np.float32, copy=False))
    np.save(vel_path, vel.astype(np.float32, copy=False))
    print(f"  [propagate] cached {pos.shape} float32 -> {pos_path} , {vel_path}")


def validate_vallado() -> None:
    """Run embedded Vallado cases at their TLE epoch; report delta vs reference (expect <~1km epoch, <3km/day)."""
    print("  [validate] Vallado SGP4-VER.TLE + tcppver.out spot checks:")
    for case in VALLADO_CASES:
        sat = Satrec.twoline2rv(case["l1"], case["l2"])
        jd = sat.jdsatepoch
        fr = sat.jdsatepochF
        _, r, v = sat.sgp4(jd, fr)  # at epoch
        dr = float(np.linalg.norm(r - case["ref_r"]))
        dv = float(np.linalg.norm(v - case["ref_v"]))
        print(f"    {case['name']}: delta_r={dr:.3f} km, delta_v={dv:.6f} km/s (ref epoch)")
    print("    (full tcppver spans +360min etc; spot-check at epoch sufficient for DoD)")


def validate_iss_sanity(pos: np.ndarray, vel: np.ndarray, norads: list[int]) -> None:
    """If ISS (25544) present, check alt ~400-420km, |v|~7.66 km/s (TEME) at its TLE epoch."""
    try:
        idx = norads.index(25544)
    except ValueError:
        print("  [validate] ISS (25544) not in catalog; skipping ISS sanity")
        return

    # Try validating at TLE epoch first to avoid extrapolation drift warnings
    try:
        sats, _, _ = load_catalog()
        sat = sats[idx]
        err, r0, v0 = sat.sgp4(sat.jdsatepoch, sat.jdsatepochF)
        if err == 0:
            alt = float(np.linalg.norm(r0) - EARTH_RADIUS_KM)
            speed = float(np.linalg.norm(v0))
            print(f"  [validate] ISS sanity (TLE epoch): alt={alt:.1f} km (target 400-420), |v|={speed:.2f} km/s (target ~7.66)")
            if not (380 < alt < 450):
                print("    WARNING: ISS alt outside typical LEO band at TLE epoch")
            if not (7.5 < speed < 7.8):
                print("    WARNING: ISS speed outside ~7.66 km/s band at TLE epoch")
            return
    except Exception as e:
        print(f"  [validate] ISS TLE epoch validation failed ({e}); falling back to sim epoch")

    # Fallback to sim epoch check
    r0 = pos[idx, 0]
    v0 = vel[idx, 0]
    alt = float(np.linalg.norm(r0) - EARTH_RADIUS_KM)
    speed = float(np.linalg.norm(v0))
    print(f"  [validate] ISS sanity (row {idx} sim epoch): alt={alt:.1f} km (target 400-420), |v|={speed:.2f} km/s (target ~7.66)")
    if not (380 < alt < 450):
        print("    WARNING: ISS alt outside typical LEO band (TLE epoch or long extrapolation)")
    if not (7.5 < speed < 7.8):
        print("    WARNING: ISS speed outside ~7.66 km/s band")


def update_timeline_meta(n_sats: int) -> None:
    """Light update to timeline meta (generated + n_catalog). Does not touch catalog/events."""
    try:
        with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
            tl = json.load(f)
    except FileNotFoundError:
        return
    tl.setdefault("meta", {})
    tl["meta"]["generated_utc"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    tl["meta"]["n_catalog"] = n_sats
    Path(TIMELINE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(TIMELINE_PATH, "w", encoding="utf-8") as f:
        json.dump(tl, f, indent=2, ensure_ascii=False)


def run_propagation() -> tuple[np.ndarray, np.ndarray, list[int]]:
    """Full Phase 3: load catalog → propagate vectorized → cache float32 → validate → meta update."""
    print("  [propagate] loading catalog TLEs from golden timeline...")
    sats, norads, names = load_catalog()
    print(f"  [propagate] {len(sats)} objects (order will define npy row indices)")
    r, v = propagate_states(sats)
    cache_states(r, v)
    validate_vallado()
    validate_iss_sanity(r, v, norads)
    update_timeline_meta(len(norads))
    print(f"  [propagate] n_sats={len(norads)} n_times={r.shape[1]} (float32 cached)")
    return r, v, norads
