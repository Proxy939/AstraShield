# AstraShield

**Real-time orbital collision avoidance with ML risk scoring, agentic planning, offline Cesium visualization, and SDR ground station.**

![AstraShield Mission Control Dashboard](docs/dashboard.png)

AstraShield is an end-to-end orbital collision-avoidance system. It ingests real catalog data (CelesTrak TLEs), propagates ~1,500 objects with validated SGP4, detects conjunctions, ranks collision risk with Machine Learning (XGBoost + SHAP), recommends avoidance maneuvers via an agentic planner, streams the results to a beautiful 3D CesiumJS globe—and physically receives live satellite signals from a custom-built SDR ground station.

🌐 **New modern landing page:** Open `web/landing/index.html` directly in any browser (or serve it) for a stunning self-contained experience featuring a live auto-rotating Cesium globe with satellite orbits, animated stats, feature cards, architecture diagram, and tech stack.

## Quick Start

```bash
pip install -r requirements.txt

# Build the golden timeline (offline reproducible simulation)
python -m astrashield build --fixture data/golden/fixtures

# Option 1: View the beautiful new landing page (no server needed)
# Just open web/landing/index.html in your browser

# Option 2: Run the full interactive demo (Flask + Socket.IO + Cesium globe)
python -m server
# open http://127.0.0.1:5000  (or the main web/index.html served by the backend)
```

The `web/landing/index.html` is a fully self-contained modern landing page (HTML + CSS + Vanilla JS + Cesium via CDN) with a live rotating globe, animated counters, features, architecture diagram, and tech stack. Perfect for demos and first impressions.

## Key Features

- **Real-time Conjunction Assessment** — SGP4 propagation combined with broad and narrow-phase CPA (Closest Point of Approach) screening.
- **Explainable ML Risk** — XGBoost models ranking risks, supplemented with SHAP values to explain the risk score dynamically.
- **Agentic Maneuver Planner** — Rule-based and LLM-traced recommendations (MANEUVER / MONITOR) calculating precise Δv adjustments to avoid collisions.
- **Offline CesiumJS Visualization** — Fully bundled offline 3D Earth globe rendering thousands of satellite entities without an internet connection.
- **SDR Pass Prediction & Ground Station** — Predicts satellite passes for our custom hardware (QFH antenna + RTL-SDR) to pull live RF signals from space.
- **Reproducible Golden Data Contract** — The entire pipeline compiles down to a single `data/golden/timeline.json` file, enforcing a strict boundary between compute and presentation.
- **Stunning Self-Contained Landing Page** — `web/landing/index.html` offers an immersive introduction to the project.

## Tech Stack

### Frontend & Dashboards
- **Modern SPA:** React 19 (TypeScript) + Vite 6 + Tailwind CSS v4 + Radix UI Primitives (Glassmorphic dark UI)
- **3D Graphics:** Three.js + `@react-three/fiber` / `@react-three/drei` for beautiful interactive Earth rendering
- **Real-Time Stream:** Socket.io-client (instantly displays simulation updates and backend monitor metrics)
- **Icons & Theme:** Lucide React

### Static Web Clients (Cesium Globe)
- **3D Earth Visualization:** CesiumJS (bundled locally for fully offline execution)
- **In-Browser Propagation:** satellite.js (runs SGP4 propagation directly client-side)
- **Landing Page:** CSS + Vanilla JS + HTML (`web/landing/index.html`)

### Backend & Core Simulation
- **Web Server:** Flask + Flask-SocketIO (handling WebSocket pipelines and telemetry broadcast via async threading)
- **SGP4 Propagation Engine:** Python `sgp4` module
- **Data Science & Physics:** NumPy, SciPy (cKDTree for broad-phase), Pandas, and Scikit-Learn

### Machine Learning & Artificial Intelligence
- **Collision Risk Scoring:** XGBoost Regressor trained on Foster 2D analytic Pc
- **ML Explainability:** SHAP (SHapley Additive exPlanations) for clear decision traceability
- **Agentic Planner:** Rule-based decision routing and trace generation for satellite maneuvers to minimize Probability of Collision (Pc)

### SDR Ground Station & Hardware
- **Telemetry Processing:** RTL-SDR Blog V4 receiver, SatDump (demodulation/decoding)
- **Physical Controls:** Custom RF front-end PCB (LNA + SAW filter), QFH antenna, and PySerial integration for Arduino-controlled antenna rotators

## Pipeline Architecture (The 10 Phases)

The project is structured into 10 decoupled phases. Every offline compute phase (2–6) writes its output into a single unified JSON contract (`timeline.json`), which the visualization layers (7–8) consume.

1. **Foundation & Config**: Global constraints, configuration variables (`config.py`), and the schema for `timeline.json`.
2. **Ingestion & Curation**: Pulls TLEs from CelesTrak and curates a simulation catalog centered on the LEO congestion zone, injecting known historical conjunctions (e.g., Iridium-33 vs. Cosmos-2251).
3. **SGP4 Propagation**: Vectorized propagation of thousands of objects into dense `.npy` cached arrays.
4. **Conjunction Detection**: Optimized cKDTree broad-phase filtering followed by high-resolution narrow-phase CPA (Closest Point of Approach) refinement to pinpoint collision risks.
5. **ML Risk Ranking**: Generates predictive risk scores for identified conjunctions and computes SHAP feature attributions.
6. **Agentic Maneuver Planner**: Analyzes high-risk events and synthesizes burn recommendations (delta-v, lead time, direction) to mitigate collision probabilities.
7. **Flask + Socket.IO Backend**: Reads the generated timeline and streams the simulation events in real-time to connected web clients.
8. **CesiumJS 3D Globe**: Offline interactive 3D visualization plotting satellite orbits and dynamically highlighting dangerous conjunctions and maneuver recommendations.
9. **SDR Ground Station**: Hardware integration. Receives live telemetry passes from NOAA/Meteor satellites using custom PCB hardware.
10. **Integration & Demo**: Combines all components into a unified, one-command offline reproducible demo suite.

## Continuous Integration (CI)

Our test suite guarantees that the simulation is fully reproducible offline.

```bash
python -m astrashield build --fixture data/golden/fixtures
pytest tests/ -q --tb=line
python scripts/verify_timeline.py
```

*(See `.github/workflows/ci.yml` + `scripts/setup_cesium.*` + `web/assets/cesium/BUNDLE_INSTRUCTIONS.txt` for details on configuring the offline globe.)*

## Requirements

- **Python 3.10+**
- See `requirements.txt` (includes `sgp4==2.23`, `numpy`, `scipy`, `xgboost`, `flask-socketio`, etc.)
- **One-time Setup:** Run `scripts/setup_cesium.ps1` (or `.sh`) to unpack the offline Cesium bundle (used by the main web app).

---

*AstraShield is an academic/capstone project. For further deep-dives, please read [`docs/architectural-design.md`](docs/architectural-design.md), check the stunning landing page at `web/landing/index.html`, or review the `LICENSE`.*

