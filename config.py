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
