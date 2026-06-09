# AstraShield — Architectural Design

<aside>
🛰️

**AstraShield** is an end-to-end orbital collision-avoidance system and real SDR ground station: it ingests real catalog data, propagates ~1,500 objects with validated SGP4, detects conjunctions, ranks collision risk with ML, recommends avoidance maneuvers via an agentic planner, streams it all to a 3D CesiumJS globe — and physically receives live satellite signals from a custom-built ground station.

This document is the **architectural contract**. Each track owns its phases and builds in parallel against the shared `timeline.json` interface. Read the global sections first, then your phase.

</aside>

## 1. System architecture at a glance

```mermaid
flowchart TD
	K["Phase 1 — Foundation & Config"]:::base
	A["CelesTrak GP / SATCAT / SOCRATES"] --> B["Phase 2 — Ingestion & Curation"]
	B --> C["Phase 3 — SGP4 Propagation"]
	C --> D["Phase 4 — Conjunction Detection"]
	D --> E["Phase 5 — ML Risk Ranking"]
	E --> F["Phase 6 — Agentic Maneuver Planner"]
	H["Phase 9 — SDR Ground Station (hardware)"] --> G
	F --> G["timeline.json — Golden Data Contract"]
	G --> I["Phase 7 — Flask + Socket.IO Backend"]
	I --> J["Phase 8 — CesiumJS 3D Globe"]
	G --> L["Phase 10 — Integration & Demo"]
	K -.-> B
	K -.-> C
	K -.-> D
	classDef base fill:#e8e8ff,stroke:#7a7aff;
```

<aside>
🔑

**The single most important architectural idea:** every offline phase (2→6 and 9) writes into one file — `data/golden/timeline.json`. The backend (7) and globe (8) only ever read that file. **Freeze this schema on Day 1, stub it, and every track integrates against the stub continuously.** This is what lets 5 people build in parallel and avoid integration hell on the final day.

</aside>

## 2. The golden data contract (`timeline.json`)

This is the interface between the *compute* half and the *presentation* half of the system. Treat it as a frozen API.

```json
{
	"meta": {
		"generated_utc": "2026-06-12T00:00:00Z",  /* demo from config.DEMO_SIM_START_UTC + pipeline */
		"sim_start_utc": "2026-06-12T00:00:00Z",  /* from config.DEMO_SIM_START_UTC */
		"sim_end_utc": "2026-06-19T00:00:00Z",
		"step_seconds": 60,
		"propagation_days": 7,
		"config": { "PC_HIGH_RISK": 1e-4, "SCREEN_DISTANCE_KM": 5.0 }  /* exact values from config.py imports */
	},
	"catalog": [
		{ "norad_id": 25544, "name": "ISS (ZARYA)", "tle_line1": "1 25544U...", "tle_line2": "2 25544...", "object_type": "PAYLOAD" }
	],
	"events": [
		{
			"event_id": "evt-0001",
			"primary": 33772, "secondary": 24946,  /* 24946=IRIDIUM_33_NORAD from config + golden fixture */
			"tca_utc": "2026-06-14T11:32:07Z",
			"miss_distance_km": 0.42,
			"relative_velocity_km_s": 11.7,
			"probability_of_collision": 3.2e-4,
			"risk_score": 0.87, "rank": 1,
			"shap": { "miss_distance_km": -0.41, "rel_velocity_km_s": 0.22, "object_size": 0.10 }
		}
	],
	"recommendations": [
		{
			"event_id": "evt-0001", "action": "MANEUVER",
			"maneuver_object_id": 25544,
			"delta_v_m_s": 0.05, "burn_direction": "along-track",
			"lead_time_hours": 18.0,
			"predicted_miss_km": 12.4, "predicted_pc": 1.1e-7,
			"rationale": "...", "confidence": 0.82
		}
	],
	"sdr_passes": [
		{ "satellite": "NOAA-19", "aos_utc": "...", "los_utc": "...", "max_elevation_deg": 72, "frequency_mhz": 137.100, "mode": "APT" }
	]
}
```

<aside>
📏

**Conventions:** all timestamps ISO-8601 UTC (`Z`); all distances km; velocities km/s; Δv in m/s; angles degrees. NORAD IDs are integers. Probabilities are floats in scientific notation. Never mix units — the globe and backend assume these exactly.

</aside>

## 3. Consolidated tech stack

| Layer | Technology (pinned) | Why this, not the alternative |
| --- | --- | --- |
| Language / env | Python 3.11/3.12, miniforge or uv (Windows) | Owns the orbital + scientific ecosystem; nothing else is close in 5 days. |
| Propagation | sgp4==2.23 (SatrecArray) | Industry-standard SGP4; vectorized over satellites × times. |
| Numerics | numpy==1.26.4 | float64 backbone for all state arrays. |
| Conjunction search | scipy==1.13.1 (cKDTree) | Textbook broad-phase; turns ~11.3B naive checks into thousands. |
| Data | pandas==2.2.2, requests==2.32.3, python-dateutil==2.9.0 | Catalog wrangling + HTTP fetch + epoch parsing. |
| ML | xgboost==2.1.1, scikit-learn==1.5.1 | Best tabular ranker + SHAP explainability; sklearn for metrics. |
| Agent | Deterministic Python tools + LLM (local via Ollama OR cached trace) + rule-based fallback | Hybrid: physics computes numbers, LLM narrates, rules guarantee offline determinism. |
| Backend | flask==3.0.3, flask-socketio==5.3.6 (threading async) | Lowest-risk real-time server for a single-room demo. |
| Frontend | Vanilla HTML/CSS/JS + CesiumJS + satellite.js | Zero build step → judges clone & open instantly; Cesium is THE geospatial globe. |
| SDR hardware | RTL-SDR Blog V4 + custom RF front-end PCB (LNA + bias-tee + 137 MHz SAW) + QFH antenna; Arduino Nano + 2× SG90 rotator | Real RF + PCB satisfies Hardware Rule #5 (jumper-wire builds penalized). |
| SDR software | SDR# (FM demod GUI) + SatDump (primary decoder) + Orbitron; pyserial==3.5 | SatDump is the modern workhorse; WXtoImg legacy fallback only. |
| Design files | KiCad / EasyEDA (PCB), Fusion 360 (antenna/mechanical) | Submittable schematics + CAD, not photos of breadboards. |
| Tooling | Git + GitHub, GitHub Actions CI, pytest | Commit history + green CI badge are graded deliverables. |

<aside>
⚠️

**Two stack decisions that must be closed before coding:**

1. **CesiumJS Ion token** → remove it. Use an offline/tokenless base imagery layer so the globe never goes black without network. Test with WiFi off.
2. **LLM choice** → pin a **local model (Ollama, e.g. Llama 3.x)** or commit a **cached LLM trace** as a static asset. A live API call breaks the byte-identical, offline `build`.
</aside>

## 4. Repository structure

```
astrashield/
	config.py            # all locked constants (Phase 1) — single source of truth
	ingest/              # Phase 2  — fetch + curate catalog
	propagate/           # Phase 3  — SGP4 → state arrays (.npy cache)
	conjunction/         # Phase 4  — broad-phase + narrow-phase CPA
		broadphase.py
		refine.py
		events.py
		validate.py
		__main__.py
	ml/                  # Phase 5  — features, labels, train, score
		features.py labels.py baseline_pc.py train.py score.py __main__.py
	agent/               # Phase 6  — maneuver planner
		tools.py maneuver.py planner.py trace.py __main__.py
	server/              # Phase 7  — Flask + Socket.IO
		app.py api.py realtime.py timeline.py __main__.py
	web/                 # Phase 8  — CesiumJS SPA
		index.html  css/style.css
		js/{main,catalog,render,events,recommendation,maneuver,socket}.js
		assets/
	sdr/                 # Phase 9  — ground station software
		passes.py schedule.py rotator.py decode.py __main__.py
	hardware/            # Phase 9  — PCB + antenna + firmware
		rotator_controller/  (KiCad)
		antenna_qfh/         (Fusion 360)
		firmware/rotator.ino
	models/risk_xgb.json # Phase 5 artifact
	data/golden/timeline.json   # THE contract
	data/golden/fixtures/       # tiny offline CI fixture
	docs/                # architecture, sdr_ground_station.md
	tests/               # pytest (Phases 3–6)
	__main__.py          # CLI: build / serve / verify
LICENSE
README.md
.github/workflows/ci.yml
requirements.txt
```

## 5. Global locked configuration (`config.py`)

```python
# Risk / screening thresholds
PC_HIGH_RISK = 1e-4          # collision probability red line
SCREEN_DISTANCE_KM = 5.0     # narrow-phase screening volume
# Catalog curation filters
ALTITUDE_FILTER_KM = 50.0    # +/- band overlap for candidate pairs
INCLINATION_FILTER_DEG = 5.0 # analysis facet only (NOT a hard cull)
# Propagation
PROPAGATION_DAYS = 7
PROPAGATION_STEP_SECONDS = 60
# Broad-phase coarse radius (LEO ~460 km/step @ 60s; v_rel up to ~15 km/s)
R_COARSE_KM = 455.0
# Catalog cap (LEO ~400-600 km centered, all inclinations)
MAX_OBJECTS = 1500

# Demo/centralized (added to fix A/B/E hardcodes):
# DEMO_FORCED_NORADS = {24946, 22675}
# EARTH_RADIUS_KM = 6378.137
# MU_KM3_S2 = 398600.4418
# SIM_START_UTC = "2026-06-12T00:00:00Z"
# SIM_END_UTC = "2026-06-19T00:00:00Z"
# DRIFT_KM_PER_MPS_PER_DAY = 260.0
# CPA_SIGMA_KM = 2.5
# (plus DEMO_SIM_START_UTC, IRIDIUM_33_NORAD, COSMOS_2251_NORAD, EARTH_RADIUS_KM, etc)
```

<aside>
🚫

**Do NOT** hardcode these numbers anywhere else in production logic. Every phase imports from `config.py`. If a value needs to change, it changes in exactly one place and the whole pipeline stays consistent.
(Demo/fixture inline values and fallbacks (e.g. in web/JS viz, tests, server defaults, docs examples) exist for offline/CI reproducibility only; web/tests/docs cleaned to use config imports or golden/API loads where possible. Production should externalize secrets and overrides via environment or external config. Note: ConfigCentralizer fixes applied for audit categories A/B/E; see added consts in §5 and code imports.)

</aside>

## 6. Team & track assignment

Five parallel tracks for 4–5 people. Phase 1 is whole-team Day 1; Phase 10 is all tracks converging on Day 5.

| Track | Owns phases | Skillset |
| --- | --- | --- |
| A — Data &amp; Dynamics | Phase 2, Phase 3 | Python, APIs, orbital mechanics |
| B — Risk Engine | Phase 4, Phase 5 | scipy/numpy, ML, statistics |
| C — Intelligence &amp; Backend | Phase 6, Phase 7 | LLM/agents, Flask, APIs |
| D — Frontend &amp; Viz | Phase 8 | JS, CesiumJS, UX |
| E — Hardware / SDR | Phase 9 | RF, PCB (KiCad), Arduino, CAD |

---

# 🏗️ The 10 phases

Each phase below follows the same template: **Objective · Inputs→Outputs · Architecture · What to do (how) · What NOT to do · Definition of Done.**

## Phase 1 — Foundation & Configuration

<aside>
👥

**Owner:** whole team, Day 1 (2–3 hrs together). **Depends on:** nothing. **Blocks:** everything.

</aside>

**Objective:** Stand up the repo skeleton, pinned environment, `config.py`, and the frozen `timeline.json` schema + stub so all tracks can start immediately.

**Inputs → Outputs:** none → repo scaffold, `requirements.txt`, `config.py`, `data/golden/timeline.json` stub, CI skeleton.

**What to do (how):**

- Create the repo tree from §4. Initialize Git with **real contributor accounts** for all teammates.
- Pin `requirements.txt` exactly (see stack table). Create the env with miniforge or `uv`.
- Write `config.py` (§5) — the single source of truth for constants.
- **Freeze `timeline.json` (§2) and commit a hand-written stub** with 1 fake event so Tracks C/D can build immediately.
- Add `.github/workflows/ci.yml` running pytest on the golden fixture.

**What NOT to do:**

<aside>
🚫

Don't let anyone start coding their phase before the `timeline.json` schema is frozen. Don't skip dependency pinning ("works on my machine" kills the build). Don't create the repo under one person's account and squash everyone's work in at the end — judges read commit history.

</aside>

**Definition of Done:** every teammate can clone, `pip install -r requirements.txt`, import `config`, and read the stub `timeline.json`. CI runs (even if trivially) and shows green.

## Phase 2 — Data Ingestion & Curation

<aside>
👥

**Owner:** Track A. **Depends on:** Phase 1. **Feeds:** Phase 3.

</aside>

**Objective:** Fetch real orbital catalog data and curate a focused, demo-relevant set of ~1,000–2,000 objects.

**Inputs → Outputs:** CelesTrak GP (TLEs) + SATCAT (metadata) + SOCRATES (validation) → curated `catalog` array (TLEs + names + object types).

**Architecture / how:**

- Pull CelesTrak GP groups; parse with `sgp4.api.Satrec.twoline2rv`. Handle **Alpha-5 NORAD IDs** (e.g. `B1234` = 111234).
- Curate by **perigee/apogee altitude-band overlap** centered on the LEO congestion zone (~400–600 km, ISS regime), keep **all inclinations**, cap at `MAX_OBJECTS`.
- **Inject the demo ground-truth:** Iridium-33 (24946=config.IRIDIUM_33_NORAD) and Cosmos-2251 (22675=config.COSMOS_2251_NORAD) pre-collision TLEs, plus debris clouds (Fengyun-1C `1999-025`, `iridium-33-debris`, `cosmos-2251-debris`). (norads from config for consistency)

**What NOT to do:**

<aside>
🚫

Don't dump the entire ~30k-object catalog — it explodes Phase 4 to billions of pairs and the globe to mush. Don't use inclination as a hard cull (it's an analysis facet only). Don't depend on Space-Track for the core demo (auth/rate limits); keep it optional for richer history.

</aside>

**Definition of Done:** a deterministic, cached curated catalog of ~1–2k objects including the Iridium-Cosmos pair, reproducible offline.

## Phase 3 — Orbit Propagation

<aside>
👥

**Owner:** Track A. **Depends on:** Phase 2. **Feeds:** Phase 4.

</aside>

**Objective:** Propagate every object over the simulation window into a dense state-vector array, validated against ground truth.

**Inputs → Outputs:** curated catalog → `(n_sats, n_times, 3)` position arrays (TEME, km) cached to `.npy`.

**Architecture / how:**

- Use `SatrecArray.sgp4(jd, fr)` → `(err, r, v)` vectorized. Build the time grid with `sgp4.api.jday`; `PROPAGATION_DAYS=7` @ `PROPAGATION_STEP_SECONDS=60` → 10,080 steps.
- Memory: float64 ≈ 726 MB (×2 transient ≈ 1.45 GB); cache as **float32 ≈ 363 MB** to `.npy`.
- **Validate vs Vallado** SGP4-VER.TLE + tcppver.out; sanity-check ISS (alt ~400–420 km, period ~92 min, ~7.66 km/s). Expect ~1 km error at epoch, ~1–3 km/day drift.

**What NOT to do:**

<aside>
🚫

Don't loop satellite-by-satellite in Python (use the vectorized `SatrecArray`). Don't hold float64 for everything — cache float32. Don't trust SGP4 for objects with period >225 min (that's SDP4/deep-space territory) without flagging it. Don't skip the Vallado validation — it's your proof of correctness for judges.

</aside>

**Definition of Done:** cached state arrays + a validation report showing agreement with Vallado test vectors and plausible ISS orbit.

## Phase 4 — Conjunction Detection

<aside>
👥

**Owner:** Track B. **Depends on:** Phase 3. **Feeds:** Phase 5.

</aside>

**Objective:** Find all close approaches across the catalog without doing the naive ~11.3B-evaluation brute force.

**Inputs → Outputs:** state arrays → list of conjunction events (pair, TCA, miss distance, relative velocity).

**Architecture / how:**

- **Broad-phase:** per timestep, build a `scipy.spatial.cKDTree` and call `query_pairs(r=R_COARSE_KM)` (≈455 km, sized for LEO ~460 km/step motion + up to ~15 km/s closing speed). This collapses C(1500,2)≈1.12M pairs × 10,080 steps from ~11.3B to thousands of candidates.
- **Sub-step CPA:** linear closest-approach time `t* = −(r₀·v_rel)/|v_rel|²`.
- **Narrow-phase:** refine at 1 s resolution + Newton iteration on `r·v = 0` for precise TCA and miss distance.

**What NOT to do:**

<aside>
🚫

Don't brute-force all-pairs-all-times (it will never finish). Don't set `R_COARSE` too small (you'll miss fast closing pairs between steps) or too large (broad-phase stops pruning). Don't report the grid-step distance as the miss distance — you must sub-sample to true CPA.

</aside>

**Definition of Done:** a deterministic event list where the injected Iridium-Cosmos approach appears with a sub-km miss distance and ~11.7 km/s relative velocity.

## Phase 5 — ML Collision Risk Prediction

<aside>
👥

**Owner:** Track B. **Depends on:** Phase 4. **Feeds:** Phase 6.

</aside>

**Objective:** Rank conjunction events by collision risk and explain each ranking.

**Inputs → Outputs:** event list → ranked events with `risk_score`, `probability_of_collision`, SHAP attributions; artifact `models/risk_xgb.json`.

**Architecture / how:**

- **Labels (hybrid):** TLEs carry **no covariance**, so operational Pc isn't directly computable. Train an XGBoost regressor on the **Foster 2D analytic Pc** as labels, then **validate ranking against SOCRATES**.
- Target `log10(risk)` where risk = probability × consequence; covariance proxied by object type + epoch age.
- Metrics: **Spearman, precision@k, AUC@1e-4** (1e-4 matches config.PC_HIGH_RISK). Inject Iridium-33 × Cosmos-2251 as the positive that must rank #1.
- Emit **SHAP** values per event for the UI "why" panel.

**What NOT to do:**

<aside>
🚫

Don't claim live "AI prediction of the future" — this is risk *ranking* validated against a known event. Don't let the ML look decorative: be ready to justify why XGBoost beats the raw analytic formula (ranks at scale + learns SOCRATES residuals). Don't train and test on the same synthetic distribution without the SOCRATES sanity check.

</aside>

**Definition of Done:** trained model that ranks the Iridium-Cosmos event #1, with SHAP explanations and reported rank metrics.

## Phase 6 — Agentic Maneuver Planner

<aside>
👥

**Owner:** Track C. **Depends on:** Phase 5. **Feeds:** Phase 7 / timeline.

</aside>

**Objective:** For high-risk events, decide MONITOR / MANEUVER / ESCALATE and compute a concrete avoidance burn.

**Inputs → Outputs:** ranked events → `recommendations` (action, Δv, direction, lead time, predicted miss/Pc, rationale, confidence).

**Architecture / how (hybrid — LOCKED):**

- **Deterministic tools** compute the numbers: `compute_cam`, `simulate_maneuver`, `rescreen`.
- **LLM orchestrates and narrates** the decision; **rule-based / decision-tree fallback** runs fully offline.
- Optimize **Pc in the B-plane**, not raw km. Rule of thumb: an along-track impulsive Δv grows separation as ~`3·Δv·t` (≈2.6 km/day per 1 cm/s). Apply CARA red/yellow/green; **always rescreen** after a simulated burn.
- Schema: `ManeuverRecommendation{event, action, maneuver_object_id, delta_v_m_s, burn_direction, lead_time_hours, predicted_miss_km, predicted_pc, rationale, confidence}`.

**What NOT to do:**

<aside>
🚫

**Do NOT call a live LLM inside `build`** — it breaks the byte-identical golden timeline. Use the rule-based planner (or a committed cached LLM trace) to generate `timeline.json`; the live LLM is for interactive narration only. Don't optimize for max distance (optimize Pc). Don't skip the mandatory post-maneuver rescreen — a burn can create a new conjunction.

</aside>

**Definition of Done:** for the Iridium-Cosmos event, a deterministic recommendation that drives Pc below threshold with a small along-track Δv, reproducible offline.

## Phase 7 — Backend & Real-Time Layer

<aside>
👥

**Owner:** Track C. **Depends on:** timeline.json. **Feeds:** Phase 8.

</aside>

**Objective:** Serve the golden timeline over REST and stream events over [Socket.IO](http://Socket.IO) to the globe.

**Inputs → Outputs:** `timeline.json` → REST endpoints + [Socket.IO](http://Socket.IO) event stream.

**Architecture / how:**

- **Flask + Flask-SocketIO**, async mode **`threading`** (NOT eventlet).
- **Client propagates** positions (satellite.js shares the sim clock); the **server replays the golden timeline and pushes only events** — keeps bandwidth tiny.
- REST: `/api/catalog`, `/api/events`, `/api/events/<id>`, `/api/recommendations`, `POST /api/simulate_maneuver`, `/api/sdr/passes`, `/api/health`.
- [Socket.IO](http://Socket.IO) server→client: `clock`, `conjunction_alert`, `recommendation`, `sdr_pass`, `state_summary`.
- `simulate_maneuver` runs async and scoped; on reconnect send a state snapshot.

**What NOT to do:**

<aside>
🚫

Don't stream full ephemerides for every object every frame (the client propagates — push events only). Don't use eventlet (threading is the locked, lower-risk choice). Don't let the server own the playback clock — Cesium does. Don't block the event loop with synchronous maneuver math.

</aside>

**Definition of Done:** globe-ready server that, from `timeline.json`, answers all REST routes and emits the scripted event stream in sync with the sim clock.

## Phase 8 — 3D Visualization (CesiumJS)

<aside>
👥

**Owner:** Track D. **Depends on:** Phase 7. **Feeds:** the demo.

</aside>

**Objective:** A polished, real-time 3D globe showing the catalog, live conjunction alerts, and the avoidance maneuver.

**Inputs → Outputs:** REST + [Socket.IO](http://Socket.IO) → interactive CesiumJS SPA (same-origin via Flask).

**Architecture / how:**

- Vanilla HTML/JS SPA served same-origin by Phase 7. **satellite.js** propagates client-side against the shared sim clock.
- **Render the bulk catalog as a `PointPrimitiveCollection`**, updated in place from batched satellite.js calls; **hero objects (1–2) as Entities** with orbit polylines.
- Draw orbit polylines in the **inertial/ECI frame** (`computeIcrfToFixedMatrix`). Throttle position updates to ~10–15 Hz and offload propagation to a **Web Worker**. Use depth occlusion, colorblind-safe palette, and a scripted demo camera.

**What NOT to do:**

<aside>
🚫

**Do NOT depend on a Cesium Ion token / online imagery** — bundle offline base imagery so the globe never goes black. Don't render 1,500 objects as individual Entities (use the primitive collection). Don't draw orbits in the fixed frame (they'll smear). Don't update every object every frame on the main thread.

</aside>

**Definition of Done:** globe runs at smooth framerate with WiFi off, shows the red→green dodge for the hero event, and has a one-key scripted camera path for the demo.

## Phase 9 — SDR Ground Station (hardware)

<aside>
👥

**Owner:** Track E. **Depends on:** Phase 1. **Feeds:** sdr_passes + the demo's "real signal" moment. Build INDEPENDENTLY so the software demo never depends on it.

</aside>

**Objective:** Physically receive and decode a live satellite signal, and schedule passes — with submittable PCB + antenna design files.

**Inputs → Outputs:** RF from space → decoded image (NOAA APT PNG) + `sdr_passes` schedule.

**Architecture / how:**

- **Signal chain:** QFH antenna → [LNA + bias-tee + 137 MHz SAW band-pass PCB] → RTL-SDR Blog V4 (R828D, 500 kHz–1.7 GHz) → SDR# FM-demod (~40 kHz) → WAV 11.025 kHz → **SatDump** (primary) / WXtoImg (legacy) → PNG. **Record raw IQ** as a fallback.
- **Hardware:** custom **RF front-end PCB** (LNA at the antenna for best Friis noise figure; filter→LNA→filter ordering) in KiCad; **fixed QFH antenna** in Fusion 360. Rotator (Arduino Nano + 2× SG90, pyserial) = firmware + scale-up path only.
- **Pass prediction:** dogfood SGP4 (`SatrecArray`) + N2YO `/radiopasses`, min-elevation ~20°. Targets: NOAA-15 137.620 / NOAA-19 137.100 MHz APT (NOAA-18 decommissioned); Meteor-M N2-3/N2-4 LRPT QPSK; ISS 145.800 FM. **Primary demo = NOAA APT.**
- Expose via `GET /api/sdr/passes` + `sdr_pass` [Socket.IO](http://Socket.IO).

**What NOT to do:**

<aside>
🚫

Don't ship a breadboard/jumper-wire build — **Hardware Rule #5 penalizes it**; you need PCB schematics + CAD. Don't put the LNA after a long cable run (kills noise figure — LNA goes at the antenna). Don't rely on abandonware WXtoImg as the only decoder (SatDump is primary). Don't target NOAA-18 (decommissioned). Don't make the software demo depend on a live pass succeeding — pre-record a decoded image as backup.

</aside>

**Definition of Done:** at least one genuinely decoded image (or recorded IQ + decode), KiCad PCB files, Fusion 360 antenna files, rotator firmware, and `docs/sdr_ground_station.md`.

## Phase 10 — Integration & Demo

<aside>
👥

**Owner:** all tracks converge, Day 5 (~10–12 hrs). **Depends on:** all phases. Builds nothing new — it assembles, proves, and presents.

</aside>

**Objective:** Wire everything behind one command, prove it reproducibly, and produce the submission.

**Architecture / how:**

- **One-command CLI:** `python -m astrashield build` (runs Phases 2–6 + 9 offline → `data/golden/timeline.json`), `serve` (Phase 7 Flask + Phase 8 globe on [localhost](http://localhost)), `verify` (Vallado + ISS checks + smoke test).
- **The 4-act narrative spine:** crowded sky → the 2009 Iridium-Cosmos collision (inject pre-collision TLEs, P4 flags, P5 ranks #1, watch them collide) → the dodge (P6 CAM, ghost orbit, red→green) → a real SDR weather image.
- **CI** runs the offline pipeline on the **committed tiny golden fixture** + pytest (Phases 3–6) + asserts the Iridium-Cosmos injection ranks #1. (CI cannot run WebGL/Cesium headless — don't try.)
- **Submission (LOCKED):** build **both** — a **2–5 min screen-recorded video (primary)** + a **≤15-slide deck (backup/leave-behind)** derived from video frames + architecture/limitations/hardware slides.
- **Repo quality:** README leads with a GIF of the dodge + one-line pitch; honest limitations section; LICENSE (MIT/Apache-2.0) + attribution (CesiumJS Apache-2.0, satellite.js MIT, sgp4 MIT); golden TLE data from CelesTrak (redistribution-OK).

**What NOT to do:**

<aside>
🚫

Don't first-integrate on Day 5 — integrate against the frozen `timeline.json` stub from Day 3, with a rough video cut by end of Day 4. Don't fabricate or squash commit history. Don't submit a private repo (disqualification risk). **Freeze commits at the deadline** — late commits read as working past the cutoff. Don't host the video on an unstable link — test it from incognito.

</aside>

**Definition of Done:** `git clone` → `build` → `serve` reproduces the demo offline; CI green; public repo tagged `round-1-submission`; video + deck uploaded before the 14 Jun 2026, 11:59 PM IST deadline.

---

## 7. Cross-phase risk register

| Risk | Severity | Mitigation |
| --- | --- | --- |
| Scope too broad for 5 days | 🔴 High | Define demo-critical core (P2→P8); SDR (P9) is parallel & independently demoable. |
| Cesium Ion token → black globe | 🔴 High | Offline base imagery; test WiFi off (Phase 8). |
| Live LLM breaks reproducible build | 🔴 High | Rule-based planner / cached trace generates timeline.json (Phase 6). |
| Integration hell on Day 5 | 🟠 Med | Freeze timeline.json contract Day 1; integrate against stub from Day 3. |
| SDR live pass fails on demo day | 🟠 Med | Pre-record decoded image + raw IQ as backup (Phase 9). |
| ML looks decorative | 🟠 Med | Crisp justification + SOCRATES validation (Phase 5). |
| Debris↔SDR narrative feels like two projects | 🟠 Med | One-sentence bridge: "we don't just simulate space, we listen to it." |
| Commit history looks fabricated | 🟠 Med | Genuine distributed commits per track from Day 1. |

<aside>
✅

**Bottom line for the team:** freeze the `timeline.json` contract today, close the two red holes (Cesium token, LLM determinism), build your phase against the stub, and keep the SDR track independent. Each track's Definition of Done is your acceptance test — when all ten are green, AstraShield is submission-ready.

</aside>