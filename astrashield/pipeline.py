"""astrashield.pipeline — offline build orchestration for the golden timeline contract.

Calls the existing phase entry points (or their core functions) in order:
    ingest (or minimal fixture catalog) → propagate → conjunction → ml → agent

The phases themselves write only their slice of data/golden/timeline.json
(catalog, events, recommendations, meta) per the architectural contract.
We just sequence them and add progress/summary.

Supports --fixture for small deterministic CI runs (3-object Iridium-Cosmos demo).
Fully offline after data/cache/ TLEs are present.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from config import PC_HIGH_RISK, SCREEN_DISTANCE_KM

TIMELINE_PATH = Path("data/golden/timeline.json")

# The 3 demo objects (exact TLEs from the golden contract / design).
# Used for --fixture small deterministic runs so we always get the Iridium-Cosmos
# conjunction + downstream events/recommendations without needing the full CelesTrak cache.
DEMO_CATALOG: list[dict[str, Any]] = [
    {
        "norad_id": 25544,
        "name": "ISS (ZARYA)",
        "tle_line1": "1 25544U 98067A   26163.00000000  .00000000  00000-0  00000-0 0  9999",
        "tle_line2": "2 25544  51.6400  10.0000 0001000  00.0000  00.0000 15.50000000 00000",
        "object_type": "PAYLOAD",
    },
    {
        "norad_id": 24946,
        "name": "IRIDIUM-33",
        "tle_line1": "1 24946U 97051A   26163.00000000  .00000000  00000-0  00000-0 0  9998",
        "tle_line2": "2 24946  86.4000  10.0000 0001000  00.0000  00.0000 14.30000000 00000",
        "object_type": "PAYLOAD",
    },
    {
        "norad_id": 22675,
        "name": "COSMOS-2251",
        "tle_line1": "1 22675U 93036A   26163.00000000  .00000000  00000-0  00000-0 0  9997",
        "tle_line2": "2 22675  74.0000  10.0000 0001000  00.0000  00.0000 14.10000000 00000",
        "object_type": "PAYLOAD",
    },
]

DEMO_SDR: list[dict[str, Any]] = [
    {
        "satellite": "NOAA-19",
        "aos_utc": "2026-06-12T12:00:00Z",
        "los_utc": "2026-06-12T12:15:00Z",
        "max_elevation_deg": 72,
        "frequency_mhz": 137.1,
        "mode": "APT",
    }
]


def _load_timeline() -> dict[str, Any]:
    if not TIMELINE_PATH.exists():
        return {
            "meta": {},
            "catalog": [],
            "events": [],
            "recommendations": [],
            "sdr_passes": [],
        }
    with TIMELINE_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _save_timeline(tl: dict[str, Any]) -> None:
    TIMELINE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TIMELINE_PATH.open("w", encoding="utf-8") as f:
        json.dump(tl, f, indent=2, ensure_ascii=False)


def _write_skeleton_with_catalog(catalog: list[dict[str, Any]]) -> dict[str, Any]:
    """Write a fresh minimal timeline containing only the supplied catalog + meta skeleton.
    Used by --fixture to guarantee a small deterministic run.
    """
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    tl: dict[str, Any] = {
        "meta": {
            "generated_utc": now,
            "sim_start_utc": "2026-06-12T00:00:00Z",
            "sim_end_utc": "2026-06-19T00:00:00Z",
            "step_seconds": 60,
            "propagation_days": 7,
            "config": {"PC_HIGH_RISK": PC_HIGH_RISK, "SCREEN_DISTANCE_KM": SCREEN_DISTANCE_KM},
        },
        "catalog": catalog,
        "events": [],
        "recommendations": [],
        "sdr_passes": DEMO_SDR,
    }
    _save_timeline(tl)
    return tl


def build(fixture: str | None = None) -> None:
    """Run the full offline pipeline and produce data/golden/timeline.json.

    Phases are executed in-process by calling the existing phase modules.
    Progress is printed by the phases themselves; we add high-level banners + final summary.

    When `fixture` is provided we inject only the 3-object Iridium-Cosmos demo catalog
    (no network, tiny deterministic run). Otherwise the full cached CelesTrak ingest runs.
    """
    print("=== AstraShield build (offline pipeline) ===")
    if fixture:
        print(f"  --fixture={fixture}  (small deterministic 3-object catalog)")
        _write_skeleton_with_catalog(DEMO_CATALOG)
        print(f"  Injected minimal catalog ({len(DEMO_CATALOG)} objects) + skeleton")
    else:
        print("  Full catalog mode (using data/cache TLEs)")
        # Full ingest (writes catalog + meta.generated_utc only)
        from ingest.celestrak import update_timeline_catalog, DEFAULT_GROUPS, FORCED_NORADS

        update_timeline_catalog(str(TIMELINE_PATH), DEFAULT_GROUPS, FORCED_NORADS)
        print("  [ingest] complete (catalog written)")

    # Phase 3 — Propagation (creates npy caches + updates meta)
    print("\n--- Phase 3: propagate ---")
    import propagate.__main__ as prop_main

    rc = prop_main.main()
    if rc != 0:
        raise RuntimeError(f"propagate failed with exit code {rc}")

    # Phase 4 — Conjunction detection (writes events)
    print("\n--- Phase 4: conjunction ---")
    import conjunction.__main__ as conj_main

    rc = conj_main.main()
    if rc != 0:
        raise RuntimeError(f"conjunction failed with exit code {rc}")

    # Phase 5 — ML scoring (updates events + writes model + metrics)
    print("\n--- Phase 5: ml ---")
    import ml.__main__ as ml_main

    rc = ml_main.main()
    if rc != 0:
        raise RuntimeError(f"ml failed with exit code {rc}")

    # Phase 6 — Agent recommendations (writes recommendations)
    print("\n--- Phase 6: agent ---")
    import agent.__main__ as agent_main

    rc = agent_main.main()
    if rc != 0:
        raise RuntimeError(f"agent failed with exit code {rc}")

    # Final summary / contract check
    tl = _load_timeline()
    cat = tl.get("catalog", [])
    evs = tl.get("events", [])
    recs = tl.get("recommendations", [])
    print("\n=== build summary ===")
    print(f"  catalog objects : {len(cat)}")
    print(f"  events          : {len(evs)}")
    print(f"  recommendations : {len(recs)}")
    if evs:
        top = sorted(evs, key=lambda e: e.get("rank", 99))[0]
        print(f"  top event       : {top.get('event_id')}  {top.get('primary')}×{top.get('secondary')}  rank={top.get('rank')}")
    print(f"  wrote           : {TIMELINE_PATH}")
    print("  (schema validated by the phases; see data/golden/timeline.json)")
    if len(evs) >= 1:
        print("Build: SUCCESS (non-empty catalog + ≥1 computed event)")
    else:
        print("Build: PARTIAL (no events produced — check prior phases / caches)")
    print("=== AstraShield build complete ===")


def verify() -> int:
    """Run the core validation gates. Returns 0 on success, non-zero on failure.

    Gates (standalone, no hard pytest dependency):
      - Vallado SGP4 verification (embedded in propagate)
      - Conjunction CPA / Iridium-Cosmos presence
      - ML: Iridium-33 (24946) × Cosmos-2251 (22675) ranks #1 by risk
    """
    print("=== AstraShield verify ===")
    failures: list[str] = []

    # 1. Propagation Vallado (always safe, no timeline dependency)
    print("[verify] propagation: Vallado cases")
    try:
        from propagate.propagate import validate_vallado

        validate_vallado()
    except Exception as e:
        failures.append(f"propagate validate_vallado: {e}")

    # 2. Conjunction gates (requires timeline + npy from prior phases)
    print("[verify] conjunction: CPA / Iridium presence")
    try:
        from conjunction.validate import validate_conjunctions

        if not validate_conjunctions(str(TIMELINE_PATH)):
            failures.append("conjunction.validate_conjunctions: Iridium-Cosmos pair not present")
    except Exception as e:
        failures.append(f"conjunction validate: {e}")

    # 3. ML rank #1 requirement (DoD)
    print("[verify] ml: Iridium-Cosmos must rank #1")
    try:
        tl = _load_timeline()
        events = tl.get("events", [])
        if not events:
            failures.append("ml rank check: no events in timeline")
        else:
            top = sorted(events, key=lambda e: e.get("rank", 99))[0]
            pair = {int(top.get("primary", -1)), int(top.get("secondary", -1))}
            if pair != {24946, 22675} or top.get("rank") != 1:
                failures.append(
                    f"ml rank check: top={top.get('primary')}/{top.get('secondary')} rank={top.get('rank')} "
                    "(expected 24946/22675 rank 1)"
                )
            else:
                print("  SUCCESS: Iridium-Cosmos (24946 × 22675) ranks #1")
    except Exception as e:
        failures.append(f"ml rank check: {e}")

    if failures:
        print("VERIFY FAILED:")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("All verification gates PASSED.")
    return 0
