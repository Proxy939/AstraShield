"""sdr — Phase 9 (SDR Ground Station software).

- passes.py: SGP4-based pass prediction (AOS/LOS, min elev 20°) for NOAA/Meteor/ISS using config observer + embedded/fallback TLEs. Pure offline.
- decode.py: documented mockable decode pipeline (RTL-SDR → IQ → demod → SatDump PNG). Stub/offline mode using sample file (no hw at import/CI).
- serial_link.py: optional pyserial rotor control (2x SG90 protocol), guarded no-op when no device / import fails.
- Feeds /api/sdr/passes (via server integration) and sdr_passes slice in timeline.json.
- Matches exact sdr_passes fields used by server/timeline, web, realtime, pipeline DEMO: satellite, aos_utc, los_utc, max_elevation_deg, frequency_mhz, mode.

Constraints (per task):
- NEVER requires physical RTL-SDR / serial / SatDump at import time or in CI.
- Reuses config + sgp4 (no new pip deps; pyserial already in requirements.txt).
- python -m sdr : prints computed passes (offline).
- Independent of live hardware; real vs placeholder documented in hardware/.
- Demo/fallback values (observer, targets, embedded TLEs, placeholders) from config/fixture for offline; production should externalize.

After changes: report explicitly for Graphify + GitPusher.
"""

from .passes import get_predicted_passes, TARGETS
from .classify import classify_frame, classify_iq, extract_sdr_features, is_model_loaded
# decode and serial_link imports removed from package __init__ (BUG-26).
# They are only imported directly where needed (e.g. sdr/decode.py __main__, or future guarded use).
# This + BUG-18 prevents mkdir side-effect on any `import sdr` or `from sdr.passes import ...`
# (which happens at server/timeline.py load and CI).

__all__ = [
    "get_predicted_passes",
    "TARGETS",
    "classify_frame",
    "classify_iq",
    "extract_sdr_features",
    "is_model_loaded",
]
