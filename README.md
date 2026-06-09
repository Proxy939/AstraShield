# AstraShield

**End-to-end orbital collision-avoidance + real SDR ground station (Python 3.11+).**

AstraShield ingests CelesTrak data, propagates with SGP4, detects/ranks conjunctions (ML), plans maneuvers (agent), visualizes on offline CesiumJS globe, and decodes live satellite signals via custom hardware.

## Quick Start

```bash
pip install -r requirements.txt
python -m astrashield build --fixture data/golden/fixtures
python -m server
# open http://127.0.0.1:5000
```

## Architecture (Phases 1-10)

- Phase 1 — Foundation & Config (config.py + frozen timeline.json)
- Phase 2 — Ingestion & Curation (ingest/celestrak)
- Phase 3 — SGP4 Propagation (propagate + .npy caches)
- Phase 4 — Conjunction Detection (broad/narrow CPA)
- Phase 5 — ML Risk Ranking (xgboost + SHAP)
- Phase 6 — Agentic Maneuver Planner (tools + trace)
- Phase 7 — Flask + Socket.IO Backend (server/)
- Phase 8 — CesiumJS 3D Globe (web/ offline bundle)
- Phase 9 — SDR Ground Station (sdr/ + hardware/firmware)
- Phase 10 — Integration & Demo (CLI + CI + video)

All offline phases write `data/golden/timeline.json`; backend/globe read-only.

## CI

```bash
python -m astrashield build --fixture data/golden/fixtures
pytest tests/ -q --tb=line
python scripts/verify_timeline.py
```

(See `.github/workflows/ci.yml` + `scripts/setup_cesium.*` + `web/assets/cesium/BUNDLE_INSTRUCTIONS.txt` for full offline globe.)

## Requirements

- Python 3.11+
- See `requirements.txt` (sgp4, numpy, scipy, flask-socketio, etc.)
- One-time: run setup script for Cesium bundle (large; for Phase 8 offline).

College project. See `docs/architectural-design.md` and `LICENSE`.
