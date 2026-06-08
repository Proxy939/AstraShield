# Graph Report - AstraShield  (2026-06-09)

## Corpus Check
- 2 files · ~4,033 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 35 nodes · 80 edges · 6 communities
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Core Architecture & Contracts|Core Architecture & Contracts]]
- [[_COMMUNITY_Parallel Team Tracks|Parallel Team Tracks]]
- [[_COMMUNITY_Data & Propagation Pipeline|Data & Propagation Pipeline]]
- [[_COMMUNITY_Risk, ML & Agentic Planner|Risk, ML & Agentic Planner]]
- [[_COMMUNITY_Visualization & Backend|Visualization & Backend]]
- [[_COMMUNITY_Hardware  SDR & Integration|Hardware / SDR & Integration]]

## God Nodes (most connected - your core abstractions)
1. `AstraShield Architectural Design` - 25 edges
2. `timeline.json Golden Data Contract` - 15 edges
3. `Phase 6 — Agentic Maneuver Planner` - 8 edges
4. `Phase 2 — Data Ingestion & Curation` - 7 edges
5. `Phase 5 — ML Collision Risk Prediction` - 7 edges
6. `Phase 10 — Integration & Demo` - 7 edges
7. `Phase 1 — Foundation & Configuration` - 6 edges
8. `Phase 4 — Conjunction Detection` - 6 edges
9. `Phase 7 — Backend & Real-Time Layer` - 6 edges
10. `Phase 8 — 3D Visualization (CesiumJS)` - 6 edges

## Surprising Connections (you probably didn't know these)
- `AstraShield README` --references--> `AstraShield Architectural Design`  [EXTRACTED]
  README.md → docs/architectural-design.md
- `AstraShield Architectural Design` --defines--> `AstraShield`  [EXTRACTED]
  docs/architectural-design.md → README.md
- `AstraShield README` --references--> `timeline.json Golden Data Contract`  [EXTRACTED]
  README.md → docs/architectural-design.md
- `AstraShield` --uses_contract--> `timeline.json Golden Data Contract`  [EXTRACTED]
  README.md → docs/architectural-design.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Parallel Team Tracks** — track_a_data_and_dynamics, track_b_risk_engine, track_c_intelligence_and_backend, track_d_frontend_and_viz, track_e_hardware_sdr [EXTRACTED 1.00]
- **10-Phase End-to-End Pipeline** — phase_1_foundation_and_configuration, phase_2_data_ingestion_and_curation, phase_3_orbit_propagation, phase_4_conjunction_detection, phase_5_ml_collision_risk_prediction, phase_6_agentic_maneuver_planner, phase_7_backend_and_realtime_layer, phase_8_3d_visualization_cesiumjs, phase_9_sdr_ground_station_hardware, phase_10_integration_and_demo [EXTRACTED 1.00]
- **Phases and Components Participating in Golden Data Contract** — phase_1_foundation_and_configuration, phase_2_data_ingestion_and_curation, phase_3_orbit_propagation, phase_4_conjunction_detection, phase_5_ml_collision_risk_prediction, phase_6_agentic_maneuver_planner, phase_7_backend_and_realtime_layer, phase_8_3d_visualization_cesiumjs, phase_9_sdr_ground_station_hardware, phase_10_integration_and_demo [EXTRACTED 1.00]
- **Iridium-Cosmos 2009 Collision Demo Scenario** — iridium_cosmos_2009, phase_2_data_ingestion_and_curation, phase_4_conjunction_detection, phase_5_ml_collision_risk_prediction, phase_6_agentic_maneuver_planner, phase_10_integration_and_demo [EXTRACTED 1.00]

## Communities (6 total, 0 thin omitted)

### Community 0 - "Core Architecture & Contracts"
Cohesion: 0.48
Nodes (7): AstraShield Architectural Design, CesiumJS 3D Globe, Phase 8 — 3D Visualization (CesiumJS), Offline Reproducible Build (no live LLM / no Ion token), Risk: Cesium Ion Token → Black Globe, Risk: Live LLM Breaks Reproducible Build, Track D — Frontend & Viz

### Community 1 - "Parallel Team Tracks"
Cohesion: 0.43
Nodes (7): AstraShield, Graphify, graphify-out Shared Project Memory, Frozen timeline.json Golden Data Contract for Parallel Development, AstraShield README, Risk: Integration Hell on Day 5, timeline.json Golden Data Contract

### Community 2 - "Data & Propagation Pipeline"
Cohesion: 0.33
Nodes (7): config.py Global Locked Configuration, Phase 10 — Integration & Demo, Phase 1 — Foundation & Configuration, Phase 9 — SDR Ground Station (hardware), Risk: SDR Live Pass Fails on Demo Day, SDR Ground Station (RTL-SDR + Custom PCB + QFH + SatDump), Track E — Hardware / SDR

### Community 3 - "Risk, ML & Agentic Planner"
Cohesion: 0.50
Nodes (5): Hybrid Agentic Maneuver Planner (Tools + LLM + Rules), Flask + Flask-SocketIO Backend, Phase 6 — Agentic Maneuver Planner, Phase 7 — Backend & Real-Time Layer, Track C — Intelligence & Backend

### Community 4 - "Visualization & Backend"
Cohesion: 0.60
Nodes (5): Iridium-33 / Cosmos-2251 2009 Collision (Demo Ground Truth), Phase 4 — Conjunction Detection, Phase 5 — ML Collision Risk Prediction, Track B — Risk Engine, XGBoost ML Risk Ranking + SHAP

### Community 5 - "Hardware / SDR & Integration"
Cohesion: 0.67
Nodes (4): CelesTrak GP / SATCAT / SOCRATES, Phase 2 — Data Ingestion & Curation, Phase 3 — Orbit Propagation, Track A — Data & Dynamics

## Knowledge Gaps
- **4 isolated node(s):** `CelesTrak GP / SATCAT / SOCRATES`, `XGBoost ML Risk Ranking + SHAP`, `Hybrid Agentic Maneuver Planner (Tools + LLM + Rules)`, `Flask + Flask-SocketIO Backend`
  These have ≤1 connection - possible missing edges or undocumented components.