"""sdr.__main__ — Entry point for `python -m sdr`.

Prints predicted passes (offline, no hardware) using SGP4 + observer from config.
Demonstrates Phase 9 pass computation that feeds /api/sdr/passes + timeline sdr_passes.

Usage:
    python -m sdr
    python -m sdr --json   # machine readable
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

# Robust import for `python -m sdr` and direct
try:
    from .passes import get_predicted_passes
except ImportError:
    from pathlib import Path
    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE.parent))
    from sdr.passes import get_predicted_passes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m sdr", description="AstraShield Phase 9 SDR pass predictor (offline SGP4)")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of human text")
    parser.add_argument("--min-elev", type=float, default=None, help="Override min elevation (default from config=20)")
    args = parser.parse_args(argv)

    print("=== Phase 9: SDR Pass Predictor (sdr/) ===")
    print("Offline SGP4 (Satrec) + observer from config. No RTL-SDR / serial required.")
    print("Targets: NOAA-19/15 (APT 137MHz), Meteor-M2 (LRPT), ISS (FM 145.8). Min elev >=20°.")
    print()

    passes = get_predicted_passes(min_elev=args.min_elev)

    if args.json:
        print(json.dumps(passes, indent=2, ensure_ascii=False))
    else:
        if not passes:
            print("No qualifying passes found in prediction window (check TLE epoch / observer).")
        else:
            print(f"Found {len(passes)} pass(es) (sorted by AOS):")
            for i, p in enumerate(passes, 1):
                dur = ""
                try:
                    aos = datetime.fromisoformat(p["aos_utc"].replace("Z", "+00:00"))
                    los = datetime.fromisoformat(p["los_utc"].replace("Z", "+00:00"))
                    dur = f"  dur={(los-aos).total_seconds()/60:.1f}min"
                except (ValueError, TypeError, KeyError):
                    pass
                print(
                    f"  {i}. {p['satellite']:12s} "
                    f"AOS={p['aos_utc']} LOS={p['los_utc']} "
                    f"max_el={p['max_elevation_deg']:.1f}° "
                    f"{p['frequency_mhz']}MHz {p['mode']}{dur}"
                )
        print()
        print("These match the sdr_passes contract (server/web/timeline):")
        print("  satellite, aos_utc, los_utc, max_elevation_deg, frequency_mhz, mode")
        print()
        print("Integration:")
        print("  - GET /api/sdr/passes  (server uses live sdr if importable, else golden timeline)")
        print("  - Socket 'sdr_pass' events")
        print("  - timeline.json sdr_passes slice (populated via astrashield build / pipeline)")
        print("  - python -m astrashield build will include computed sdr_passes")

    print("=== sdr complete (fully offline) ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
