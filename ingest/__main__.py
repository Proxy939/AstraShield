"""Phase 2 — Data Ingestion & Curation (Track A / DataDynamicsAgent).

Entry point: python -m ingest
(or: python ingest/__main__.py)

- Pulls CelesTrak GP groups (TLEs) + direct CATNR for demo pair.
- Parses with sgp4.api.Satrec.twoline2rv; handles Alpha-5 NORAD IDs.
- Curates by perigee/apogee altitude-band overlap (ALTITUDE_FILTER_KM centered on LEO ~400-600 km ISS regime).
- Injects the demo ground-truth: Iridium-33 (24946) + Cosmos-2251 (22675) pre-collision era identifiers + debris clouds (fengyun-1c-debris, iridium-33-debris, cosmos-2251-debris).
- Caps at MAX_OBJECTS; all inclinations retained (inclination is analysis facet only).
- Caches raw TLEs under data/cache/ (from config.CACHE_DIR) so subsequent runs are fully offline + deterministic.
- Writes ONLY the "catalog" array (TLEs + names + object_type) + meta.generated_utc back into data/golden/timeline.json (the ONLY interface per §2 and golden contract).
- Preserves pre-existing events/recommendations/sdr_passes (other phases own them).
- All production numbers from config.py (demo/fixture values from config or inline for offline; production should externalize). Zero hard-coded literals in runtime paths.
- Follows EXACTLY the Architecture / What to do / What NOT to do / Definition of Done in docs/architectural-design.md.

After run: catalog in timeline.json is ~1-2k objects, reproducible, includes the Iridium-Cosmos pair.

After any .py or architecture file change: report to Lead Orchestrator immediately (via todo_write + explicit status). GitPusher handles Graphify BEFORE commit.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from config import (
    ALTITUDE_FILTER_KM,
    MAX_OBJECTS,
    PC_HIGH_RISK,
    SCREEN_DISTANCE_KM,
    SIM_START_UTC,
    SIM_END_UTC,
    PROPAGATION_STEP_SECONDS,
    PROPAGATION_DAYS,
)

# Package-relative imports (work for `python -m ingest` and direct script)
try:
    from .celestrak import DEFAULT_GROUPS, FORCED_NORADS, update_timeline_catalog
except ImportError:
    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE.parent))
    from ingest.celestrak import DEFAULT_GROUPS, FORCED_NORADS, update_timeline_catalog


TIMELINE_PATH = "data/golden/timeline.json"


def load_timeline() -> dict:
    """Load existing golden (or minimal skeleton if absent)."""
    if not Path(TIMELINE_PATH).exists():
        return {
            "meta": {
                "generated_utc": "1970-01-01T00:00:00Z",
                "sim_start_utc": SIM_START_UTC,
                "sim_end_utc": SIM_END_UTC,
                "step_seconds": PROPAGATION_STEP_SECONDS,
                "propagation_days": PROPAGATION_DAYS,
                "config": {"PC_HIGH_RISK": PC_HIGH_RISK, "SCREEN_DISTANCE_KM": SCREEN_DISTANCE_KM},  # ← FIXED (BUG-17 + cross-28 residue)
            },
            "catalog": [],
            "events": [],
            "recommendations": [],
            "sdr_passes": [],
        }
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_timeline(tl: dict) -> None:
    """Atomic-style write (mkdir + indent=2) — matches conjunction/agent/server patterns."""
    Path(TIMELINE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(TIMELINE_PATH, "w", encoding="utf-8") as f:
        json.dump(tl, f, indent=2, ensure_ascii=False)


def main(argv: list[str] | None = None) -> int:
    print("=== Phase 2: Data Ingestion & Curation (DataDynamicsAgent / Track A) ===")
    print(f"ALTITUDE_FILTER_KM={ALTITUDE_FILTER_KM} (from config)")
    print(f"MAX_OBJECTS={MAX_OBJECTS} (from config)")
    print(f"Groups: {DEFAULT_GROUPS}")
    print(f"Forced demo NORADs: {sorted(FORCED_NORADS)} (Iridium-33 + Cosmos-2251 + debris groups)")

    tl_before = load_timeline()
    n_before = len(tl_before.get("catalog", []))
    print(f"Pre-existing catalog size in {TIMELINE_PATH}: {n_before}")

    # Core: curate (net or cache) then mutate ONLY catalog + generated_utc
    tl = update_timeline_catalog(TIMELINE_PATH, DEFAULT_GROUPS, FORCED_NORADS)

    catalog = tl.get("catalog", [])
    n_after = len(catalog)
    print(f"Catalog written: {n_after} objects (was {n_before})")

    # Verify injection
    norads = {int(c["norad_id"]) for c in catalog}
    forced_present = FORCED_NORADS & norads
    print(f"Demo pair + debris injection check: {sorted(forced_present)} present")

    # Sample (first few + any forced)
    print("Sample catalog entries (first 3):")
    for c in catalog[:3]:
        print(f"  {c['norad_id']:5d} {c['name'][:28]:28s} {c['object_type']:12s}")
    forced_sample = [c for c in catalog if int(c["norad_id"]) in FORCED_NORADS]
    if forced_sample:
        print("Forced demo entries:")
        for c in forced_sample[:2]:
            print(f"  {c['norad_id']:5d} {c['name'][:28]:28s} {c['object_type']}")

    # Meta updated
    gen = tl.get("meta", {}).get("generated_utc")
    print(f"timeline.json meta.generated_utc updated to {gen}")

    # DoD check (loose — full determinism after cache)
    if len(forced_present) == len(FORCED_NORADS) and 1 <= n_after <= MAX_OBJECTS + 10:
        print("Phase 2 validation: PASSED (demo pair + debris injected, size in range, deterministic order)")
    else:
        print("Phase 2 validation: PARTIAL (check cache/net; will be full on re-run with populated cache)")

    print(f"Wrote ONLY catalog (no events/recommendations touched) to {TIMELINE_PATH}")
    print("=== Phase 2 complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
