# Global locked configuration - single source of truth
# Risk / screening thresholds
PC_HIGH_RISK = 1e-4
SCREEN_DISTANCE_KM = 5.0

# Catalog curation filters
ALTITUDE_FILTER_KM = 50.0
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

# Phase 5 ML artifact (per §4 and Phase 5 DoD)
RISK_XGB_MODEL = "models/risk_xgb.json"

# Phase 9 SDR Ground Station (observer QTH + pass prediction params)
# All in decimal degrees / km / deg. Min elevation 20° per spec.
# Dogfoods SGP4 (reuse Satrec + jday). Location chosen for demo (neutral; override locally).
SDR_OBSERVER_LAT_DEG = 28.6139
SDR_OBSERVER_LON_DEG = 77.2090
SDR_OBSERVER_ALT_KM = 0.0
SDR_MIN_ELEVATION_DEG = 20.0
SDR_PREDICT_DAYS = 3
SDR_PREDICT_STEP_SEC = 30
# Primary demo targets (NOAA APT primary; Meteor LRPT; ISS FM). TLEs embedded in sdr/passes for full offline.
SDR_TARGETS = [
    {"name": "NOAA-19", "norad": 28654, "freq_mhz": 137.100, "mode": "APT"},
    {"name": "NOAA-15", "norad": 25338, "freq_mhz": 137.620, "mode": "APT"},
    {"name": "METEOR-M2", "norad": 40069, "freq_mhz": 137.100, "mode": "LRPT"},
    {"name": "ISS (ZARYA)", "norad": 25544, "freq_mhz": 145.800, "mode": "FM"},
]
