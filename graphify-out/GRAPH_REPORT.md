# Graph Report - .  (2026-06-10)

## Corpus Check
- 141 files · ~774,344 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 648 nodes · 1066 edges · 40 communities (32 shown, 8 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 22 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_REST API & Events Layer|REST API & Events Layer]]
- [[_COMMUNITY_Timeline CLI & Phase Orchestration|Timeline CLI & Phase Orchestration]]
- [[_COMMUNITY_ML Baseline Probability Engine|ML Baseline Probability Engine]]
- [[_COMMUNITY_AstraShield CLI Pipeline|AstraShield CLI Pipeline]]
- [[_COMMUNITY_Conjunction Broad-Phase Detection|Conjunction Broad-Phase Detection]]
- [[_COMMUNITY_SGP4 Propagation Package|SGP4 Propagation Package]]
- [[_COMMUNITY_Socket.IO JavaScript Library|Socket.IO JavaScript Library]]
- [[_COMMUNITY_System Architecture & Config|System Architecture & Config]]
- [[_COMMUNITY_XGBoost Risk Model Artifact|XGBoost Risk Model Artifact]]
- [[_COMMUNITY_Frontend Module Namespace|Frontend Module Namespace]]
- [[_COMMUNITY_CesiumJS Render Engine|CesiumJS Render Engine]]
- [[_COMMUNITY_SDR Ground Station Software|SDR Ground Station Software]]
- [[_COMMUNITY_SDR Serial Rotor Control|SDR Serial Rotor Control]]
- [[_COMMUNITY_Golden Data Contract|Golden Data Contract]]
- [[_COMMUNITY_Satellite.js Propagation Library|Satellite.js Propagation Library]]
- [[_COMMUNITY_SDR Decode Pipeline|SDR Decode Pipeline]]
- [[_COMMUNITY_Main Game Loop (Phase 8)|Main Game Loop (Phase 8)]]
- [[_COMMUNITY_Integration & CI Tests|Integration & CI Tests]]
- [[_COMMUNITY_Conjunction Event Handling|Conjunction Event Handling]]
- [[_COMMUNITY_WebSocket Client Module|WebSocket Client Module]]
- [[_COMMUNITY_Screen Generation Scripts|Screen Generation Scripts]]
- [[_COMMUNITY_Recommendation Display Module|Recommendation Display Module]]
- [[_COMMUNITY_AstraShield Package Init|AstraShield Package Init]]
- [[_COMMUNITY_Conjunction Package Init|Conjunction Package Init]]
- [[_COMMUNITY_Cesium Shell Setup|Cesium Shell Setup]]
- [[_COMMUNITY_ML Package Init|ML Package Init]]
- [[_COMMUNITY_Test Suite Package|Test Suite Package]]
- [[_COMMUNITY_Maneuver JS Module|Maneuver JS Module]]
- [[_COMMUNITY_Integration & Demo Phase|Integration & Demo Phase]]
- [[_COMMUNITY_Bug Fixes & Audit Documentation|Bug Fixes & Audit Documentation]]
- [[_COMMUNITY_Phase Screen Mockups & Design System|Phase Screen Mockups & Design System]]
- [[_COMMUNITY_SaaS Deploy Configs (Render)|SaaS Deploy Configs (Render)]]
- [[_COMMUNITY_Community 33|Community 33]]
- [[_COMMUNITY_Community 35|Community 35]]
- [[_COMMUNITY_Community 36|Community 36]]
- [[_COMMUNITY_Community 38|Community 38]]

## God Nodes (most connected - your core abstractions)
1. `run_propagation()` - 15 edges
2. `load_timeline()` - 15 edges
3. `generate_recommendation()` - 14 edges
4. `build()` - 14 edges
5. `attach_scores()` - 14 edges
6. `SerialRotorLink` - 13 edges
7. `datetime` - 12 edges
8. `get_predicted_passes()` - 12 edges
9. `Phase 8 Main Bootstrap (main.js)` - 12 edges
10. `compute_cam()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `foster_analytic_pc` --semantically_similar_to--> `predict_new_pc()`  [INFERRED] [semantically similar]
  ml/baseline_pc.py → agent/tools.py
- `Phase 1 – Foundation & Configuration` --references--> `Phase 1: Foundation Configuration Screen`  [INFERRED]
  docs/architectural-design.md → web/assets/screens/phase_1_foundation_configuration/screen.png
- `Phase 5 – ML Collision Risk Prediction` --implements--> `XGBoost Risk Scoring Model`  [EXTRACTED]
  docs/architectural-design.md → ml/train.py
- `Phase 6 – Agentic Maneuver Planner` --implements--> `Rule-Based Maneuver Planner Fallback`  [EXTRACTED]
  docs/architectural-design.md → agent/planner.py
- `Phase 8 – CesiumJS 3D Globe` --references--> `Phase 8: Collision Impact Simulation Screen`  [INFERRED]
  docs/architectural-design.md → web/assets/screens/phase_8_collision_impact_view_simulation/screen.png

## Import Cycles
- 1-file cycle: `sdr/passes.py -> sdr/passes.py`
- 1-file cycle: `server/realtime.py -> server/realtime.py`
- 1-file cycle: `ingest/__init__.py -> ingest/__init__.py`
- 1-file cycle: `propagate/__init__.py -> propagate/__init__.py`
- 1-file cycle: `server/app.py -> server/app.py`

## Hyperedges (group relationships)
- **Golden Iridium-Cosmos event injection + ranking + rec flow** — astrashield_pipeline_ensure_golden_iridium_cosmos_event, data_golden_timeline, data_golden_timeline_events, golden_iridium_cosmos_event, ml_score_attach_scores, ml_score_compute_metrics, agent_maneuver_generate_recommendation, data_golden_timeline_recommendations [EXTRACTED 1.00]
- **Maneuver sim + mandatory rescreen + post-burn viz** — agent_maneuver_generate_recommendation, agent_tools_simulate_maneuver, agent_tools_rescreen, agent_tools_predict_new_pc, server_api_api_simulate_maneuver, web_js_render_createGhostOrbit [EXTRACTED 1.00]
- **Central timeline.json read/write contract across phases + UI** — astrashield_pipeline_build, astrashield_pipeline_ensure_golden_iridium_cosmos_event, data_golden_timeline, data_golden_timeline_catalog, data_golden_timeline_events, data_golden_timeline_recommendations, ingest_celestrak_update_timeline_catalog, propagate_propagate_load_catalog, ml_score_attach_scores, server_api_api_simulate_maneuver, web_js_catalog_loadCatalog, web_js_main_boot [EXTRACTED 1.00]
- **Phase Demo Mockup Screens** — phase_1_foundation_configuration_screen, phase_2_data_ingestion_curation_screen, phase_3_orbit_propagation_screen, phase_4_conjunction_detection_screen, phase_5_ml_collision_risk_prediction_screen, phase_6_agentic_maneuver_planner_screen, phase_7_backend_real_time_monitor_screen, phase_8_collision_impact_view_simulation_screen, phase_9_sdr_ground_station_monitor_screen, phase_10_integration_demo_dashboard_screen [INFERRED 0.85]
- **Render Deployment Configuration** — render_yaml, requirements_server_txt, runtime_txt, ASTRASHIELD_FIX_AND_DEPLOY_GUIDE_OPTION1 [EXTRACTED 1.00]
- **Live Cesium Globe Entry Points** — web_index_html, web_cesium_code_html [INFERRED 0.95]

## Communities (40 total, 8 thin omitted)

### Community 0 - "REST API & Events Layer"
Cohesion: 0.06
Nodes (60): events array (ranked conjunctions), recommendations array (maneuver plans), Event, api_catalog(), api_event(), api_events(), api_health(), api_recommendations() (+52 more)

### Community 1 - "Timeline CLI & Phase Orchestration"
Cohesion: 0.07
Nodes (53): foster_analytic_pc, foster_analytic_pc(), get_sigma_km(), Foster 2D analytic Pc (baseline labels for XGBoost in Phase 5).  Per Phase 5: -, Return Foster 2D analytic Pc in [0, 1].      Both rel_velocity_km_s and object s, extract_features(), object_size_proxy(), ndarray (+45 more)

### Community 2 - "ML Baseline Probability Engine"
Cohesion: 0.06
Nodes (51): load_timeline(), main(), Any, Path, agent/__main__.py Phase 6 Agentic Maneuver Planner — CLI / build step entry poin, save_timeline(), choose_maneuver_object_id(), generate_recommendation() (+43 more)

### Community 3 - "AstraShield CLI Pipeline"
Cohesion: 0.07
Nodes (43): find_close_pairs_at_timestep(), ndarray, Broad-phase conjunction search using scipy cKDTree (per-timestep).  Per Phase 4, Given (n_sats, 3) positions at one fixed time, return sorted list of (i, j) with, Run broadphase over all timesteps.      positions: float64 (n_sats, n_times, 3), run_broadphase(), build_event(), dedup_and_filter_events() (+35 more)

### Community 4 - "Conjunction Broad-Phase Detection"
Cohesion: 0.09
Nodes (33): propagate — Phase 3 (SGP4 Propagation) package (Track A / DataDynamicsAgent).  P, main(), Phase 3 — Orbit Propagation (Track A / DataDynamicsAgent).  Entry point: python, build_time_grid(), cache_states(), load_catalog(), propagate_states(), ndarray (+25 more)

### Community 5 - "SGP4 Propagation Package"
Cohesion: 0.13
Nodes (26): a(), ae(), c(), Ce(), d(), e(), Ee(), f() (+18 more)

### Community 6 - "Socket.IO JavaScript Library"
Cohesion: 0.07
Nodes (33): AstraShield System, Collision Avoidance Maneuver B-Plane Optimization, CelesTrak TLE Ingestion, GitHub Actions CI Pipeline, cKDTree Broad-Phase Conjunction Search, Global Configuration (config.py), Deterministic Offline Build Path, Flask + Socket.IO Backend (+25 more)

### Community 7 - "System Architecture & Config"
Cohesion: 0.08
Nodes (25): scikit_learn, num_parallel_tree, num_trees, model, name, learner, attributes, feature_names (+17 more)

### Community 8 - "XGBoost Risk Model Artifact"
Cohesion: 0.13
Nodes (21): Catalog Module (Astra.catalog), Events Module (Astra.events), AstraShield Global Namespace (window.AstraShield), Recommendation Module (Astra.recommendation), Render Module (Astra.render), Socket Module (Astra.socket), Deep Space Dark Theme (#0a0a0f background), Scripted Demo Camera Path (Press D) (+13 more)

### Community 9 - "Frontend Module Namespace"
Cohesion: 0.13
Nodes (19): _alpha5_to_int(), fetch_catnr(), fetch_group(), _fetch_text(), _get_cache_path(), _parse_tle_text(), celestrak — CelesTrak GP fetch + curation logic for Phase 2.  See __init__.py an, Robust 3-line (name + 1 + 2) or bare 1+2 parser for CelesTrak TLE output. (+11 more)

### Community 10 - "CesiumJS Render Engine"
Cohesion: 0.17
Nodes (16): createGhostOrbit(), createHeroEntity(), createHeroOrbitPolyline(), createViewer(), eciKmToCartesian(), init(), initColors(), initPointCollection() (+8 more)

### Community 11 - "SDR Ground Station Software"
Cohesion: 0.16
Nodes (17): datetime, sdr — Phase 9 (SDR Ground Station software).  - passes.py: SGP4-based pass predi, main(), sdr.__main__ — Entry point for `python -m sdr`.  Prints predicted passes (offlin, _elevation_at(), _find_passes_for_sat(), get_predicted_passes(), _get_tle() (+9 more)

### Community 12 - "SDR Serial Rotor Control"
Cohesion: 0.12
Nodes (19): AstraShield Bug Fixes & Conformance Patches, BUG-2: web/index.html Root Redirects to Static Mockup, AstraShield Fix, Simulate & Deploy Guide, Option 1: Single Render Web Service, Phase 10: Integration Demo Dashboard / EOL Screen Mockup, Phase 1: Foundation Configuration Screen Mockup, Phase 2: Data Ingestion & Curation Screen Mockup, Phase 3: Orbit Propagation Screen Mockup (+11 more)

### Community 13 - "Golden Data Contract"
Cohesion: 0.15
Nodes (8): sdr/serial_link.py — Optional pyserial link for rotor control (Phase 9).  Protoc, Point rotor. Clamped to reasonable servo range (0-180 per SG90 typical)., One-shot helper. Used by scripts or decode during pass., Guarded serial rotor controller. No-op when unavailable or disabled., Attempt open. Returns True only on real success., Send raw command. Returns (ok, response_or_error). Always safe., send_rotor_command(), SerialRotorLink

### Community 14 - "Satellite.js Propagation Library"
Cohesion: 0.11
Nodes (17): catalog, PC_HIGH_RISK, SCREEN_DISTANCE_KM, events, meta, config, generated_utc, ml_metrics (+9 more)

### Community 15 - "SDR Decode Pipeline"
Cohesion: 0.22
Nodes (9): b(), f(), M(), q(), u(), v(), w(), y() (+1 more)

### Community 16 - "Main Game Loop (Phase 8)"
Cohesion: 0.27
Nodes (13): build(), _ensure_golden_iridium_cosmos_event(), _get_sdr_passes(), _load_timeline(), Any, astrashield.pipeline — offline build orchestration for the golden timeline contr, Write a fresh minimal timeline containing only the supplied catalog + meta skele, Run the full offline pipeline and produce data/golden/timeline.json.      Phases (+5 more)

### Community 17 - "Integration & CI Tests"
Cohesion: 0.24
Nodes (12): decode_pipeline(), _ensure_placeholder(), _ensure_sample_iq(), _ensure_sdr_dir(), list_decoders(), Any, Path, sdr/decode.py — Mockable RTL-SDR → SatDump decode pipeline for Phase 9.  Per arc (+4 more)

### Community 18 - "Conjunction Event Handling"
Cohesion: 0.22
Nodes (11): data/golden/timeline.json (golden contract), evt-0001 Iridium-33 (24946) x Cosmos-2251 (22675) golden event, timeline.json contract (meta/catalog/events/recommendations/sdr_passes), web/js/catalog.js (api + TLE satrecs), loadCatalog (fetch /api/catalog or golden fallback), boot + wireDataAndSockets + game loop, web/js/render.js Cesium globe + worker prop, createGhostOrbit (post-maneuver dodge visual) (+3 more)

### Community 19 - "WebSocket Client Module"
Cohesion: 0.24
Nodes (9): Load timeline (relative), replace ONLY catalog + generated_utc, write back. Retu, Load timeline (relative), replace ONLY catalog + generated_utc, write back. Retu, update_timeline_catalog(), load_timeline(), main(), Phase 2 — Data Ingestion & Curation (Track A / DataDynamicsAgent).  Entry point:, Load existing golden (or minimal skeleton if absent)., Atomic-style write (mkdir + indent=2) — matches conjunction/agent/server pattern (+1 more)

### Community 20 - "Screen Generation Scripts"
Cohesion: 0.31
Nodes (7): advanceTime(), boot(), loop(), startLoop(), triggerPositionUpdate(), wireControls(), wireDataAndSockets()

### Community 21 - "Recommendation Display Module"
Cohesion: 0.22
Nodes (9): catalog array (curated TLEs), _classify_object_type(), curate_catalog(), _perigee_apogee_alt_km(), Approx mean perigee/apogee altitude (km) using Satrec elements + Keplerian a(e)., Approx mean perigee/apogee altitude (km) using Satrec elements + Keplerian a(e)., Return curated list[ {norad_id, name, tle_line1, tle_line2, object_type} ]., Return curated list[ {norad_id, name, tle_line1, tle_line2, object_type} ]. (+1 more)

### Community 23 - "AstraShield Package Init"
Cohesion: 0.25
Nodes (3): Basic pytest tests for the astrashield build pipeline and phases (3-6).  These a, The core CI invariant: Iridium-33 x Cosmos-2251 must be the top-ranked event., test_iridium_cosmos_is_rank_1()

### Community 24 - "Conjunction Package Init"
Cohesion: 0.40
Nodes (5): main(), astrashield — unified CLI entry point.  python -m astrashield build [--fixture D, Run the core validation gates. Returns 0 on success, non-zero on failure.      G, Run the core validation gates. Returns 0 on success, non-zero on failure.      G, verify()

### Community 25 - "Cesium Shell Setup"
Cohesion: 0.53
Nodes (4): handleConjunctionAlert(), renderEventList(), selectEvent(), showToast()

### Community 27 - "Test Suite Package"
Cohesion: 0.67
Nodes (5): generate_screens(), get_standardized_sidebar(), inject_clock(), replace_sidebar(), update_cesium_globe_sidebar()

### Community 28 - "Maneuver JS Module"
Cohesion: 0.60
Nodes (3): renderSHAP(), showRecommendation(), showWhyForEvent()

### Community 29 - "Integration & Demo Phase"
Cohesion: 0.83
Nodes (3): createGhostOrbit(), setManeuverResult(), simulate()

## Knowledge Gaps
- **62 isolated node(s):** `ndarray`, `generated_utc`, `sim_start_utc`, `sim_end_utc`, `step_seconds` (+57 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PC_HIGH_RISK (CARA red line 1e-4)` connect `Socket.IO JavaScript Library` to `ML Baseline Probability Engine`, `AstraShield CLI Pipeline`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Why does `load_model_for_scoring()` connect `Timeline CLI & Phase Orchestration` to `System Architecture & Config`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **What connects `agent/__main__.py Phase 6 Agentic Maneuver Planner — CLI / build step entry poin`, `agent/maneuver.py High-level maneuver recommendation generation (Phase 6). Uses`, `Produce one full ManeuverRecommendation dict for a ranked event.      Exact sche` to the rest of the system?**
  _235 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `REST API & Events Layer` be split into smaller, more focused modules?**
  _Cohesion score 0.06433566433566433 - nodes in this community are weakly interconnected._
- **Should `Timeline CLI & Phase Orchestration` be split into smaller, more focused modules?**
  _Cohesion score 0.0672316384180791 - nodes in this community are weakly interconnected._
- **Should `ML Baseline Probability Engine` be split into smaller, more focused modules?**
  _Cohesion score 0.06203007518796992 - nodes in this community are weakly interconnected._
- **Should `AstraShield CLI Pipeline` be split into smaller, more focused modules?**
  _Cohesion score 0.07058823529411765 - nodes in this community are weakly interconnected._