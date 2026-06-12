"""celestrak — CelesTrak GP fetch + curation logic for Phase 2.

See __init__.py and __main__.py for full contract.
All relative paths; imports ONLY from config the locked constants.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Iterable

import requests
from sgp4.api import Satrec

from config import ALTITUDE_FILTER_KM, CACHE_DIR, DEMO_FORCED_NORADS, EARTH_RADIUS_KM, MAX_OBJECTS, MU_KM3_S2, SDR_TARGETS


# Demo ground-truth NORADs that must be forced in (even if alt band marginal)
FORCED_NORADS: set[int] = DEMO_FORCED_NORADS.union({t["norad"] for t in SDR_TARGETS})  # from config (was {24946, 22675})

# Focused LEO + debris groups (public CelesTrak, no auth). See docs/architectural-design.md
# Using verified group slugs from CelesTrak /NORAD/elements/ (2026-06).
DEFAULT_GROUPS: list[str] = [
    "active",
    "starlink",
    "oneweb",
    "iridium-NEXT",
    "stations",
    "analyst",
    "fengyun-1c-debris",
    "iridium-33-debris",
    "cosmos-2251-debris",
]


def _alpha5_to_int(satnum_field: str) -> int:
    """Convert TLE 5-char satnum (cols 3-7) to int. Handles Alpha-5 (A=10 ... Z=35)."""
    s = (satnum_field or "").strip().upper()
    if not s:
        return 0
    if len(s) == 5 and not s[0].isdigit():
        # Alpha-5 e.g. B1234 -> 11*10000 + 1234 = 111234
        letter_val = ord(s[0]) - ord("A") + 10
        if 10 <= letter_val <= 35:
            try:
                return letter_val * 10000 + int(s[1:])
            except ValueError:
                pass
    try:
        return int(s)
    except ValueError:
        return 0


def _classify_object_type(name: str) -> str:
    """Heuristic object_type from common CelesTrak name patterns (PAYLOAD / DEBRIS / ROCKET BODY / UNKNOWN).
    Sufficient for schema; full SATCAT optional per design.
    """
    n = (name or "").upper()
    if "DEB" in n or "FRAG" in n or "DEBRIS" in n:
        return "DEBRIS"
    if "R/B" in n or "ROCKET" in n or "BOOSTER" in n or "AKM" in n:
        return "ROCKET BODY"
    
    # Common active payload keywords
    payload_keywords = [
        "STARLINK", "ONEWEB", "IRIDIUM", "COSMOS", "ISS", "NOAA", "METEOR", "TIANGONG", "ZARYA",
        "ASTRA", "GPS", "GALILEO", "GLONASS", "BEIDOU", "INTELSAT", "SES", "INMARSAT", "EUTELSAT"
    ]
    if any(kw in n for kw in payload_keywords):
        return "PAYLOAD"
    return "UNKNOWN"


def _get_cache_path(group_or_cat: str) -> str:
    """Cache raw TLE responses under data/cache/ for offline reproducibility."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    safe = group_or_cat.replace("-", "_").replace("?", "_").replace("=", "_")
    return os.path.join(CACHE_DIR, f"celestrak_{safe}.tle")


def _fetch_text(url: str, cache_key: str) -> str:
    """Fetch with cache: if cached file exists use it (offline); else GET + save."""
    cache = _get_cache_path(cache_key)
    if os.path.exists(cache):
        with open(cache, "r", encoding="utf-8") as f:
            return f.read()
    resp = requests.get(url, timeout=60, headers={"User-Agent": "AstraShield-ingest/1.0"})
    resp.raise_for_status()
    text = resp.text
    with open(cache, "w", encoding="utf-8") as f:
        f.write(text)
    return text


def fetch_group(group: str) -> list[tuple[int, str, str, str]]:
    """Fetch one GP group as list of (norad_id:int, name:str, tle_line1, tle_line2)."""
    url = f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle"
    text = _fetch_text(url, group)
    return _parse_tle_text(text)


def fetch_catnr(norad: int) -> list[tuple[int, str, str, str]]:
    """Fetch single object by CATNR (guarantees forced demo pair even if not in groups)."""
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=tle"
    text = _fetch_text(url, f"catnr_{norad}")
    return _parse_tle_text(text)


def _parse_tle_text(text: str) -> list[tuple[int, str, str, str]]:
    """Robust 3-line (name + 1 + 2) or bare 1+2 parser for CelesTrak TLE output."""
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    out: list[tuple[int, str, str, str]] = []
    i = 0
    while i < len(lines):
        if lines[i].startswith("1 "):
            l1 = lines[i]
            if i + 1 < len(lines) and lines[i + 1].startswith("2 "):
                l2 = lines[i + 1]
                name = "UNKNOWN"
                if i > 0:
                    prev = lines[i - 1]
                    if not prev.startswith(("1 ", "2 ")):
                        name = prev
                norad = _alpha5_to_int(l1[2:7])
                out.append((norad, name, l1, l2))
                i += 2
                continue
        i += 1
    return out


def _perigee_apogee_alt_km(l1: str, l2: str) -> tuple[float, float]:
    """Approx mean perigee/apogee altitude (km) using Satrec elements + Keplerian a(e)."""
    try:
        sat = Satrec.twoline2rv(l1, l2)
        e = float(sat.ecco)
        n = float(sat.no_kozai)  # rad/min
        if n <= 0.0:
            return -9999.0, -9999.0
        n_rad_s = n / 60.0
        mu = MU_KM3_S2
        a = (mu / (n_rad_s * n_rad_s)) ** (1.0 / 3.0)
        rp = a * (1.0 - e) - EARTH_RADIUS_KM
        ra = a * (1.0 + e) - EARTH_RADIUS_KM
        return rp, ra
    except Exception:  # noqa: BLE001
        # data/calc issue for perigee (bad TLE elements etc); sentinel return per design
        return -9999.0, -9999.0


def curate_catalog(
    groups: Iterable[str] | None = None,
    forced: set[int] | None = None,
) -> list[dict]:
    """Return curated list[ {norad_id, name, tle_line1, tle_line2, object_type} ].

    - Pulls listed groups (or DEFAULT_GROUPS).
    - Keeps objects whose perigee/apogee band overlaps LEO congestion zone (400-600km +/- ALTITUDE_FILTER_KM).
    - Always forces inclusion of demo pair + (by fetch) debris clouds.
    - Dedups by norad, caps at MAX_OBJECTS (forced first, then lowest norad).
    - Sorts by norad_id for deterministic row order in Phase 3 SatrecArray / state arrays.
    """
    if groups is None:
        groups = DEFAULT_GROUPS
    if forced is None:
        forced = FORCED_NORADS

    # band for overlap filter (design: centered ~400-800km LEO regime)
    band_low = 400.0 - float(ALTITUDE_FILTER_KM)
    band_high = 800.0 + float(ALTITUDE_FILTER_KM)  # generous to include Iridium/Cosmos ~780 with margin

    collected: dict[int, dict] = {}

    # 1. bulk groups
    for g in groups:
        try:
            tles = fetch_group(g)
            print(f"  [celestrak] {g}: {len(tles)} TLEs (from cache or net)")
            for norad, name, l1, l2 in tles:
                if norad in collected:
                    continue
                rp, ra = _perigee_apogee_alt_km(l1, l2)
                overlaps = (ra >= band_low and rp <= band_high)
                is_forced = norad in forced
                if overlaps or is_forced:
                    collected[norad] = {
                        "norad_id": norad,
                        "name": name,
                        "tle_line1": l1,
                        "tle_line2": l2,
                        "object_type": _classify_object_type(name),
                    }
        except Exception as exc:
            # fetch/curate group fail (network, parse, data issues); WARN + continue per original resilience
            print(f"  [celestrak] WARN: group {g} failed ({exc}); continuing")

    # 2. force the critical pair via direct CATNR (guarantees presence + fresh TLE)
    for nid in sorted(forced):
        if nid not in collected:
            try:
                for norad, name, l1, l2 in fetch_catnr(nid):
                    if norad == nid:
                        collected[norad] = {
                            "norad_id": norad,
                            "name": name,
                            "tle_line1": l1,
                            "tle_line2": l2,
                            "object_type": _classify_object_type(name),
                        }
                        print(f"  [celestrak] forced CATNR {nid} injected: {name}")
                        break
            except Exception as exc:
                # CATNR fetch fail (data/network); log WARN (non-fatal for other objects)
                print(f"  [celestrak] WARN: CATNR {nid} fetch failed ({exc})")

    # 3. assemble, prioritize forced, cap, sort by norad (stable for array indexing)
    items = list(collected.values())
    forced_items = [it for it in items if it["norad_id"] in forced]
    other_items = [it for it in items if it["norad_id"] not in forced]
    other_items.sort(key=lambda x: x["norad_id"])
    items = forced_items + other_items[: max(0, int(MAX_OBJECTS) - len(forced_items))]
    items.sort(key=lambda x: x["norad_id"])

    print(
        f"  [celestrak] curated {len(items)} objects (MAX_OBJECTS={MAX_OBJECTS}, "
        f"forced={len(forced_items)}, band=[{band_low:.0f},{band_high:.0f}] km)"
    )
    return items


def update_timeline_catalog(
    timeline_path: str = "data/golden/timeline.json",
    groups: Iterable[str] | None = None,
    forced: set[int] | None = None,
) -> dict:
    """Load timeline (relative), replace ONLY catalog + generated_utc, write back. Return the tl."""
    import json
    from pathlib import Path

    tl: dict
    try:
        with open(timeline_path, "r", encoding="utf-8") as f:
            tl = json.load(f)
    except FileNotFoundError:
        tl = {"meta": {}, "catalog": [], "events": [], "recommendations": [], "sdr_passes": []}

    catalog = curate_catalog(groups, forced)
    tl["catalog"] = catalog
    tl.setdefault("meta", {})
    tl["meta"]["generated_utc"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    Path(timeline_path).parent.mkdir(parents=True, exist_ok=True)
    with open(timeline_path, "w", encoding="utf-8") as f:
        json.dump(tl, f, indent=2, ensure_ascii=False)

    return tl
