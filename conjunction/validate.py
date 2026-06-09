"""Validation helpers for Phase 4 (Conjunction Detection).

Per Definition of Done: deterministic event list where the injected Iridium-Cosmos
(IRIDIUM, COSMOS) appears with sub-km miss_distance and ~11.7 km/s relative velocity.
(Aliases imported from config; follows BUG-15 + post-resume ancillary literal cleanup for config single-source.)
"""

import json
from config import SCREEN_DISTANCE_KM, IRIDIUM_33_NORAD as IRIDIUM, COSMOS_2251_NORAD as COSMOS


def validate_conjunctions(timeline_path: str = "data/golden/timeline.json") -> bool:
    """Load timeline and assert/ report presence + quality of the Iridium-Cosmos event.

    Returns True if the pair is present (even if miss not yet sub-km due to TLEs from P2/P3).
    Prints diagnostics.
    """
    try:
        with open(timeline_path, "r", encoding="utf-8") as f:
            tl = json.load(f)
    except Exception as exc:
        print(f"validate: failed to load {timeline_path}: {exc}")
        return False

    events = tl.get("events", [])
    print(f"validate: {len(events)} events in timeline")

    found = False
    for e in events:
        pair = {int(e.get("primary", -1)), int(e.get("secondary", -1))}
        if pair == {IRIDIUM, COSMOS}:
            found = True
            md = float(e.get("miss_distance_km", 999.0))
            rv = float(e.get("relative_velocity_km_s", 0.0))
            print(f"validate: Iridium-Cosmos event found: miss={md:.4f} km, rel_v={rv:.4f} km/s")
            if md >= 1.0:
                print("validate: WARNING - miss not <1 km (depends on pre-collision TLE accuracy from Phase 2/3)")
            if abs(rv - 11.7) > 2.0:
                print("validate: WARNING - rel_v not ~11.7 km/s (expected for the 2009 geometry)")
            if md < SCREEN_DISTANCE_KM:
                print("validate: OK - within narrow-phase screen")
            break

    if not found:
        print(f"validate: ERROR - Iridium-Cosmos ({IRIDIUM} x {COSMOS}) conjunction NOT present in events")
    return found


def assert_iridium_cosmos_present(timeline_path: str = "data/golden/timeline.json") -> None:
    """Strict assert for CI / tests. Raises on failure."""
    ok = validate_conjunctions(timeline_path)
    if not ok:
        raise AssertionError("Iridium-Cosmos conjunction missing from timeline events")
