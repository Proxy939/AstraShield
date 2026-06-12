# Global locked configuration - single source of truth
# Risk / screening thresholds
PC_HIGH_RISK = 1e-4
SCREEN_DISTANCE_KM = 5.0

# Catalog curation filters
ALTITUDE_FILTER_KM = 50.0
# Analysis-only inclination band (deg). Per architectural-design.md section 5 this
# is NOT a hard cull - used for grouping/diagnostics, not for dropping objects.
INCLINATION_FILTER_DEG = 5.0


# Propagation
PROPAGATION_DAYS = 7
PROPAGATION_STEP_SECONDS = 60
R_COARSE_KM = 455.0
MAX_OBJECTS = 1500

# Inter-phase compute caches (Phase 3 writes state arrays for Phase 4; ONLY timeline.json is the public contract)
CACHE_DIR = "data/cache"
POSITIONS_NPY = "data/cache/positions.npy"
VELOCITIES_NPY = "data/cache/velocities.npy"

# Phase 5 ML artifacts
RISK_XGB_MODEL = "models/risk_xgb.json"
RISK_METRICS_JSON = "models/risk_metrics.json"  # honest holdout metrics (Spearman 0.855)

# Phase 9 SDR classifier artifacts (Model 2)
SDR_CLASSIFIER_MODEL = "models/sdr_classifier.json"
SDR_LABEL_CLASSES = "models/sdr_label_classes.npy"

# Phase 9 SDR Ground Station (observer QTH + pass prediction params)
# All in decimal degrees / km / deg. Min elevation 20° per spec.
# Dogfoods SGP4 (reuse Satrec + jday). Location chosen for demo (neutral; override locally).
SDR_OBSERVER_LAT_DEG = 28.6139
SDR_OBSERVER_LON_DEG = 77.2090
SDR_OBSERVER_ALT_KM = 0.0
SDR_MIN_ELEVATION_DEG = 20.0
SDR_PREDICT_DAYS = 3
SDR_PREDICT_STEP_SEC = 30
# Primary demo targets (2026-verified live satellites).
# NOAA APT is FULLY RETIRED: NOAA-18 decommissioned 2025-06-06, NOAA-19 2025-08-13, NOAA-15 2025-08-19.
# Meteor-M2 (40069) had attitude failure Dec 2022 — dropped.
# Primary = Meteor-M2-4 (59051, 137.900 MHz LRPT, fully operational 2026).
# Secondary = Meteor-M2-3 (57166, 137.900 MHz LRPT, tilted antenna -> fading but usable).
# Tertiary = ISS 145.800 FM (always passes, easy to receive).
SDR_TARGETS = [
    {"name": "METEOR-M2-4", "norad": 59051, "freq_mhz": 137.900, "mode": "LRPT"},
    {"name": "METEOR-M2-3", "norad": 57166, "freq_mhz": 137.900, "mode": "LRPT"},
    {"name": "ISS (ZARYA)",  "norad": 25544, "freq_mhz": 145.800, "mode": "FM"},
]

# Demo / golden seeds (single source for tests, server defaults, docs references).
# Values match data/golden/fixtures/small_catalog.json, data/golden/timeline.json meta,
# and the Iridium-Cosmos narrative contract. Import from here to avoid literals.
DEMO_SIM_START_UTC = "2026-06-12T00:00:00Z"
IRIDIUM_33_NORAD = 24946
COSMOS_2251_NORAD = 22675
EARTH_RADIUS_KM = 6378.137

# Misc demo/UI fallbacks (NOT production data; used for client viz seeds or mock when /api absent)
# Load real via /api/catalog + /api/events (which serve golden timeline) or direct golden fetch in dev.
DEMO_FAKE_CLOCK_PROB = 0.08
MS_PER_MINUTE = 60000  # 60s * 1000ms; used for client sim time steps
# Fly camera coords + other viz numbers (e.g. 8,42,0,25,12,48 etc) are Phase 8 narrative camera paths only;
# they are not data/config and left in JS with comments (no python-config import for vanilla JS; use /api/meta in future).

# Centralized constants from audit (A,B,E hardcodes) - added per ConfigCentralizerAgent task.
# DEMO_FORCED_NORADS unifies the IRIDIUM/COSMOS pair; physics consts for propagation/sdr/agent.
# SIM window + drift + sigma for agent/tools, sdr, propagate, trace, server shims, tests.
# Keep all prior existing. Import these in consuming modules; update from config imports.
DEMO_FORCED_NORADS = {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}
MU_KM3_S2 = 398600.4418
SIM_START_UTC = DEMO_SIM_START_UTC
SIM_END_UTC = "2026-06-19T00:00:00Z"
DRIFT_KM_PER_MPS_PER_DAY = 260.0
CPA_SIGMA_KM = 2.5
# EARTH_RADIUS_KM already present above; retained for compatibility.
