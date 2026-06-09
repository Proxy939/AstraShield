# AstraShield

**Real-time orbital collision avoidance with ML risk scoring, agentic planning, offline Cesium visualization, and SDR ground station.**

AstraShield ingests CelesTrak TLEs, propagates objects with SGP4, detects and ranks conjunctions using XGBoost + SHAP, recommends maneuvers via an agentic planner, visualizes everything on a fully offline CesiumJS 3D globe, and supports live SDR satellite signal decoding with custom hardware.

🌐 **New modern landing page:** Open `web/landing/index.html` directly in any browser (or serve it) for a stunning self-contained experience featuring a live auto-rotating Cesium globe with satellite orbits, animated stats, feature cards, architecture diagram, and tech stack.

## Quick Start

```bash
pip install -r requirements.txt

# Build golden timeline (offline reproducible)
python -m astrashield build --fixture data/golden/fixtures

# Option 1: View the beautiful new landing page (no server needed)
# Just open web/landing/index.html in your browser

# Option 2: Run the full interactive demo (Flask + Socket.IO + Cesium globe)
python -m server
# open http://127.0.0.1:5000  (or the main web/index.html served by the backend)
```

The new `web/landing/index.html` is a fully self-contained modern landing page (HTML + CSS + Vanilla JS + Cesium via CDN) with live rotating globe, animated counters, features, architecture diagram, and tech stack. Perfect for demos and first impressions.

## Key Features

- **Real-time Conjunction Assessment** — SGP4 propagation + broad/narrow CPA screening
- **Explainable ML Risk** — XGBoost models with SHAP values for risk_score
- **Agentic Maneuver Planner** — Rule-based + traceable recommendations (MANEUVER / MONITOR)
- **Offline CesiumJS Visualization** — No Ion dependency, fully bundled globe with satellite entities
- **SDR Pass Prediction** — Predicts satellite passes for custom ground station (QFH antenna + RTL-SDR)
- **Reproducible Golden Data** — `data/golden/timeline.json` contract for all phases
- **Stunning Self-Contained Landing Page** — `web/landing/index.html` (see Quick Start)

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

- Python 3.10+
- See `requirements.txt` (sgp4==2.23, numpy, scipy, xgboost, flask-socketio, etc.)
- One-time: run `scripts/setup_cesium.ps1` (or .sh) for the offline Cesium bundle (used by the main web app).

College project. See `docs/architectural-design.md`, the new stunning landing page at `web/landing/index.html`, and `LICENSE`.
