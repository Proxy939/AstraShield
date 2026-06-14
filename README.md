# AstraShield: Real-Time Orbital Conjunction Assessment & SDR Ground Station

**An end-to-end, production-grade space situational awareness (SSA) and orbital collision-avoidance platform.**

---

## 1. System Overview & Core Capabilities

AstraShield is an integrated hardware-software platform designed to address the challenges of Low Earth Orbit (LEO) space traffic management. As the density of LEO constellations grows, real-time tracking, accurate hazard assessment, and automated mitigation planning become crucial. AstraShield provides a complete space situational awareness (SSA) solution through the following integrated pipelines:

1. **High-Fidelity Physical Propagation**: Vectorized SGP4 orbital mechanics engine tracking over 1,500 active satellites.
2. **Spatial Partitioning & Screening**: C-accelerated broad-phase spatial partition filters capable of screening billions of candidate pairings.
3. **Machine Learning Risk Classification**: Gradient-boosted decision tree architectures (XGBoost) combined with game-theoretic explainability (SHAP).
4. **Agentic Maneuver Synthesis**: Impulsive delta-v avoidance trajectory modeling and automated orbital rescreening.
5. **Real-Time Telemetry Streaming**: WebSocket-driven client-server synchronization clock and asynchronous simulation engines.
6. **3D Geospatial Visualization**: Low-overhead WebGL rendering on fully offline CesiumJS digital twins.
7. **Physical SDR Ground Station**: ALT-AZ rotator tracking mounts, custom RF front-end PCBs, and quadrifilar helix (QFH) satellite signal reception systems.

### System Dashboard Overview
Below is a screenshot of the main **AstraShield Mission Control Dashboard**, displaying the live 3D orbital propagation, conjunction event lists, risk alerts, machine learning recommendation traces, and simulated maneuver planners:

![AstraShield Mission Control Dashboard](docs/dashboard.png)

---

## 2. Complete Repository Directory Map

AstraShield is organized as a decoupled multi-package repository. Below is a detailed file-by-file map:

```
astrashield/
├── config.py                      # Global locked constants & single source of truth for physics, ML, and SDR
├── __main__.py                    # Main CLI entry point supporting 'build', 'serve', and 'verify' commands
├── pipeline.py                    # Master orchestrator coordinates Phases 2 through 6 and Phase 9
│
├── ingest/                        # Phase 2: Catalog Data Ingestion & Curation
│   ├── __init__.py                # Module initialization and package exports
│   ├── celestrak.py               # Ingests and parses active satellite GP TLE files from CelesTrak
│   └── classify.py                # Classifies spacecraft types (PAYLOAD, DEBRIS, ROCKET BODY, UNKNOWN)
│
├── propagate/                     # Phase 3: High-Performance Vectorized SGP4 Propagation
│   ├── __init__.py                # Package exports
│   ├── engine.py                  # Implements vectorized SGP4 propagation via SatrecArray
│   └── validator.py               # Validates trajectory outputs against Vallado test vectors
│
├── conjunction/                   # Phase 4: Spatial Collision Screening & TCA Refinement
│   ├── __init__.py                # Package exports
│   ├── broadphase.py              # C-accelerated spatial partition search using scipy.spatial.cKDTree
│   ├── refine.py                  # Newton-Raphson root-finding solving r_rel * v_rel = 0 for TCA
│   └── events.py                  # Structuring and filtering of detected close approach events
│
├── ml/                            # Phase 5: Machine Learning Risk Classifier & SHAP Explainability
│   ├── __init__.py                # Package exports
│   ├── features.py                # Feature extraction: miss_distance_km, rel_velocity_km_s, object_size
│   ├── labels.py                  # Label generation using Foster 2D Analytical Probability of Collision
│   ├── train.py                   # Trains and saves the XGBoost Regressor model
│   └── score.py                   # Scores conjunction events and computes SHAP attribution values
│
├── agent/                         # Phase 6: Agentic Maneuver Planner & Trajectory Optimizer
│   ├── __init__.py                # Package exports
│   ├── tools.py                   # Pure functions for impulsive drift calculation and rescreening
│   ├── maneuver.py                # Generates avoidance recommendations (MONITOR vs MANEUVER)
│   ├── trace.py                   # Generates structured narration and decision traces
│   └── planner.py                 # Batch planner orchestrating recommendations for the timeline
│
├── server/                        # Phase 7: Real-Time Flask + Socket.IO Backend Server
│   ├── __init__.py                # Package exports
│   ├── app.py                     # Flask application initializer and API routing declarations
│   ├── api.py                     # REST endpoints serving catalog, events, and recommendations
│   ├── realtime.py                # WebSockets lifecycle, room handling, and clock tick broadcasts
│   └── timeline.py                # Operations for loading and querying the golden timeline JSON file
│
├── web/                           # Phase 8: CesiumJS 3D Web UI & React Dashboards
│   ├── index.html                 # Main SPA dashboard entry point
│   ├── css/
│   │   └── style.css              # Custom styling for glassmorphic elements and dark mode interfaces
│   ├── js/
│   │   ├── main.js                # Frontend orchestrator initializing the app and WebSocket client
│   │   ├── render.js              # CesiumJS primitives, Earth meshes, and polyline visualization layers
│   │   ├── socket.js              # WebSocket connection lifecycle and event listeners
│   │   └── controls.js            # Interactive UI handlers for the clock controls and maneuver simulation
│   └── assets/
│       └── cesium/                # Local offline CesiumJS library bundle
│
├── sdr/                           # Phase 9: SDR Ground Station Pass Predictor & Tracking Link
│   ├── __init__.py                # Package exports
│   ├── passes.py                  # Computes AOS/LOS and max elevations for observer coordinates
│   ├── rotator.py                 # Generates tracking angles and handles calibration procedures
│   ├── serial_link.py             # Establishes PySerial link to Arduino-controlled rotator mounts
│   └── decode.py                  # Automates digital demodulation and decoding via SatDump CLI
│
├── hardware/                      # Phase 9: Hardware Design Artifacts & Firmware Files
│   ├── rotator_controller/        # KiCad schematics and layout design files for the rotator PCB
│   ├── antenna_qfh/               # Fusion 360 mechanical CAD files for the 137 MHz QFH antenna
│   └── firmware/
│       └── rotator/
│           └── rotator.ino        # C++ firmware running on the Arduino Nano rotator controller
│
├── data/                          # Shared Simulation Storage
│   ├── cache/                     # Vectorized propagation caches (.npy) and downloaded TLE files
│   └── golden/
│       ├── timeline.json          # The golden contract separating compute and presentation
│       └── fixtures/              # Deterministic offline TLE test datasets
│
├── models/                        # Persisted Machine Learning Artifacts
│   ├── risk_xgb.json              # Serialized XGBoost regressor model
│   └── risk_metrics.json          # Metrics validating model performance against holdout datasets
│
└── tests/                         # Pytest Suite
    ├── test_propagate.py          # Validates propagation trajectories against analytical paths
    ├── test_conjunction.py        # Validates cKDTree and Newton-Raphson CPA calculations
    ├── test_ml.py                 # Validates feature extraction, training, and SHAP calculations
    └── test_agent.py              # Validates maneuver recommendations and rescreening
```

---

## 3. The Golden Data Contract Structure

The integration between the offline compute pipeline and the online visualization layer is mediated by a single JSON document: `data/golden/timeline.json`. This contract decouples the backend simulation architecture from the frontend rendering engines.

```json
{
  "meta": {
    "generated_utc": "2026-06-12T00:00:00Z",
    "sim_start_utc": "2026-06-12T00:00:00Z",
    "sim_end_utc": "2026-06-19T00:00:00Z",
    "step_seconds": 60,
    "propagation_days": 7,
    "config": {
      "PC_HIGH_RISK": 1e-4,
      "SCREEN_DISTANCE_KM": 5.0,
      "CPA_SIGMA_KM": 2.5
    }
  },
  "catalog": [
    {
      "norad_id": 25544,
      "name": "ISS (ZARYA)",
      "tle_line1": "1 25544U 98067A   26159.28821174  .00006674  00000+0  12624-3 0  9996",
      "tle_line2": "2 25544  51.6333 344.1431 0006937 146.3340 213.8090 15.49664883570378",
      "object_type": "PAYLOAD"
    }
  ],
  "events": [
    {
      "event_id": "evt-0000",
      "primary": 22675,
      "secondary": 24946,
      "tca_utc": "2026-06-14T07:10:33Z",
      "miss_distance_km": 0.28,
      "relative_velocity_km_s": 11.68,
      "probability_of_collision": 5.8e-4,
      "risk_score": 0.92,
      "rank": 1,
      "shap": {
        "miss_distance_km": -0.52,
        "rel_velocity_km_s": 0.18,
        "object_size": 0.12
      }
    }
  ],
  "recommendations": [
    {
      "event_id": "evt-0000",
      "action": "MANEUVER",
      "maneuver_object_id": 24946,
      "delta_v_m_s": 0.05,
      "burn_direction": "along-track",
      "lead_time_hours": 18.0,
      "predicted_miss_km": 10.03,
      "predicted_pc": 1.87e-7,
      "rationale": "High-risk event (Pc=5.80e-04). Selected 24946 for 0.05 m/s along-track burn T-18.0h. Drift model gives +9.75 km miss. Rescreened Pc=1.87e-07 (below 1e-4).",
      "confidence": 0.85
    }
  ],
  "sdr_passes": [
    {
      "satellite": "METEOR-M2-4",
      "aos_utc": "2026-06-12T05:14:20Z",
      "los_utc": "2026-06-12T05:28:45Z",
      "max_elevation_deg": 72.4,
      "frequency_mhz": 137.900,
      "mode": "LRPT"
    }
  ]
}
```

---

## 4. Mathematical & Physics Foundations

### SGP4 Orbit Propagation
The SGP4 model is the standard mathematical propagator for trackable space objects, modeling changes in Keplerian orbital elements under the influence of environmental perturbations.

```
                   z (Celestial North)
                   ^
                   |    /| (Inclination i)
                   |   / |
                   |  /  |
                   | /   +---> Satellite Position r(t)
                   |/   /
                   o---+-------------> y
                  / \ /
                 /   v Ascending Node
                /
               x (Vernal Equinox)
```

The state vector of a spacecraft is defined in the True Equator Mean Equinox (TEME) inertial frame as:

$$\mathbf{x}(t) = \begin{bmatrix} \mathbf{r}_{\text{TEME}}(t) \\ \mathbf{v}_{\text{TEME}}(t) \end{bmatrix} \in \mathbb{R}^6$$

where:
- $\mathbf{r}_{\text{TEME}}(t) = \left[ x_{\text{TEME}}, y_{\text{TEME}}, z_{\text{TEME}} \right]^T$ (position in km)
- $\mathbf{v}_{\text{TEME}}(t) = \left[ v_x, v_y, v_z \right]^T$ (velocity in km/s)

These coordinates are calculated from Two-Line Element (TLE) epoch parameters:

$$\left( \mathbf{r}_{\text{TEME}}(t), \mathbf{v}_{\text{TEME}}(t) \right) = \Phi_{\text{SGP4}}\left(\text{TLE}, t - t_0\right)$$

To display these orbits on a 3D Earth map, coordinates are converted to the rotating Earth-Centered Earth-Fixed (ECEF) frame. This conversion accounts for the Greenwich Mean Sidereal Time ($\theta_{\text{GMST}}$) rotation around the Z-axis:

$$\mathbf{r}_{\text{ECEF}}(t) = \mathbf{R}_z(-\theta_{\text{GMST}}) \cdot \mathbf{r}_{\text{TEME}}(t)$$

$$\mathbf{R}_z(-\theta_{\text{GMST}}) = \begin{bmatrix} \cos(\theta_{\text{GMST}}) & \sin(\theta_{\text{GMST}}) & 0 \\ -\sin(\theta_{\text{GMST}}) & \cos(\theta_{\text{GMST}}) & 0 \\ 0 & 0 & 1 \end{bmatrix}$$

$$\theta_{\text{GMST}} = 280.46061837 + 360.98564736629 \cdot \left(JD(t) - 2451545.0\right) \pmod{360^{\circ}}$$

### Broad-Phase Spatial Partitioning
Given $N$ satellites, the number of potential conjunctions to evaluate over a 3D space-time grid of $T$ steps is:

$$\text{Total Combinations} = T \times \frac{N(N - 1)}{2}$$

For $N = 1,500$ and $T = 10,080$ (a 7-day window with 1-minute steps), this requires over $1.13 \times 10^{10}$ calculations. 

AstraShield optimizes this calculation using a 3D spatial partitioning algorithm (`scipy.spatial.cKDTree`) applied at each timestep $t_i$. This divides the $O(N^2)$ search space into $O(N \log N)$ operations:

$$\mathcal{T}_i = \text{Build-cKDTree}\left( \left\{ \mathbf{r}_{\text{ECEF}, j}(t_i) \right\}_{j=1}^N \right)$$

$$\mathcal{C}_i = \text{Query-Pairs}\left( \mathcal{T}_i, R_{\text{coarse}} \right)$$

where:
- $\mathcal{C}_i$ is the set of satellite pairs closer than $R_{\text{coarse}}$.
- $R_{\text{coarse}}$ is the filtering threshold set to $455.0\text{ km}$, calculated to catch fast-moving satellites between $60$-second steps:

$$R_{\text{coarse}} \ge \left( v_1 + v_2 \right)_{\text{max}} \cdot \Delta t_{\text{step}} \approx 15 \text{ km/s} \times 30 \text{ s} = 450 \text{ km}$$

### Narrow-Phase Closest Point of Approach (CPA) Refinement
For every satellite pair identified in the broad-phase filter, the system calculates the exact Time of Closest Approach (TCA) and the minimum miss distance.

Let the relative position and velocity vectors of two satellites be:

$$\mathbf{r}_{\text{rel}}(t) = \mathbf{r}_2(t) - \mathbf{r}_1(t)$$

$$\mathbf{v}_{\text{rel}}(t) = \mathbf{v}_2(t) - \mathbf{v}_1(t)$$

$$\mathbf{a}_{\text{rel}}(t) = \mathbf{a}_2(t) - \mathbf{a}_1(t)$$

At the closest point of approach, the relative position and relative velocity vectors are orthogonal:

$$f(t) = \mathbf{r}_{\text{rel}}(t) \cdot \mathbf{v}_{\text{rel}}(t) = 0$$

Using an initial estimate $t_0$ from the broad-phase filter, the system runs a Newton-Raphson iteration to solve for $f(t) = 0$:

$$t_{k+1} = t_k - \frac{f(t_k)}{f'(t_k)} = t_k - \frac{\mathbf{r}_{\text{rel}}(t_k) \cdot \mathbf{v}_{\text{rel}}(t_k)}{\|\mathbf{v}_{\text{rel}}(t_k)\|^2 + \mathbf{r}_{\text{rel}}(t_k) \cdot \mathbf{a}_{\text{rel}}(t_k)}$$

This iteration runs until updates converge within a tolerance:

$$|t_{k+1} - t_k| < 10^{-4} \text{ seconds}$$

yielding the exact time of closest approach ($t_{\text{TCA}}$) and the minimum separation distance:

$$d_{\text{miss}} = \|\mathbf{r}_{\text{rel}}(t_{\text{TCA}})\|\text{ km}$$

### Foster 2D Collision Probability ($P_c$)
Since TLE files do not include covariance data, AstraShield estimates collision probabilities using the Foster 2D analytical model.

The algorithm defines an Encounter Frame (B-plane) centered on the primary satellite at $t_{\text{TCA}}$. The Z-axis of this frame aligns with the relative velocity vector:

$$\mathbf{z}_{\text{B}} = \frac{\mathbf{v}_{\text{rel}}(t_{\text{TCA}})}{\|\mathbf{v}_{\text{rel}}(t_{\text{TCA}})\|}$$

The X and Y axes form an orthogonal plane (the B-plane) perpendicular to this relative velocity:

$$\mathbf{x}_{\text{B}} = \frac{\mathbf{r}_{\text{rel}}(t_{\text{TCA}})}{\|\mathbf{r}_{\text{rel}}(t_{\text{TCA}})\|}$$

$$\mathbf{y}_{\text{B}} = \mathbf{z}_{\text{B}} \times \mathbf{x}_{\text{B}}$$

```
                       Greenwich Meridian / Rotating Earth
                                       |
                                       v
                             +-------------------+
                             |     B-Plane       |
                             |       (y)         |
                             |        ^          |
                             |        |          |
                             |   o----+----> (x) |  <-- Miss Distance (d_miss)
                             |  TCA   |          |
                             |        |          |
                             +--------+----------+
                                     /
                                    / Relative Velocity Vector
                                   / (z_B, Normal to B-Plane)
                                  v
```

The isotropic standard deviation in the B-plane is defined as $\sigma_x = \sigma_y = \sigma$, where $\sigma$ is set to $2.5\text{ km}$ via `config.CPA_SIGMA_KM`. Let $R$ be the combined hard-body radius of the two objects. The collision probability $P_c$ is calculated by integrating the Gaussian probability density function over a circle of radius $R$ centered at the relative position $(d_{\text{miss}}, 0)$:

$$P_c = \frac{1}{2\pi \sigma^2} \iint_{\text{Circle}(R)} \exp\left( -\frac{(x - d_{\text{miss}})^2 + y^2}{2\sigma^2} \right) \,dx\,dy$$

Expanding the integrand into a power series yields the analytical approximation used by AstraShield:

$$P_c \approx \exp\left( -\frac{d_{\text{miss}}^2}{2\sigma^2} \right) \cdot \left[ 1 - \exp\left( -\frac{R^2}{2\sigma^2} \right) \right]$$

### Impulsive Along-Track Maneuver Model
Applying a delta-v burn along-track changes the satellite's orbital energy and semi-major axis, causing a linear drift in relative position over time.

For small, impulsive burns, the change in semi-major axis $\Delta a$ is:

$$\Delta a \approx \frac{2 a^2 v}{\mu} \Delta v$$

where $\mu$ is the Earth's standard gravitational parameter ($398,600.44\text{ km}^3/\text{s}^2$ from `config.MU_KM3_S2`). The difference in orbital period $\Delta T$ creates a relative along-track drift:

$$\Delta d(\Delta t) \approx 3 \cdot \Delta v \cdot \Delta t \cdot \text{scaling factor}$$

In AstraShield, this drift rate is configured as:

$$\text{DRIFT\_KM\_PER\_MPS\_PER\_DAY} = 260.0 \text{ km / (m/s) / day}$$

For a burn applied $\Delta t_{\text{hours}}$ before TCA, the updated separation distance is:

$$d_{\text{new}} = d_{\text{miss}} + \text{DRIFT\_KM\_PER\_MPS\_PER\_DAY} \times |\Delta v| \times \left( \frac{\Delta t_{\text{hours}}}{24} \right)$$

This updated distance is used to calculate the post-maneuver collision probability ($P_{c,\text{new}}$).

---

## 5. Detailed Pipeline Breakdown (Phases 1–10)

```
 Compute Pipeline   ------------------------------------------------------------->  Presentation Layers
 
 [Phase 1: Config]
       |
       v
 [Phase 2: Ingest]  -->  Downloads TLE files from CelesTrak
       |
       v
 [Phase 3: Propagate]--> Runs vectorized SGP4, caches arrays to .npy
       |
       v
 [Phase 4: Conjunction]--> Identifies close approaches (cKDTree + Newton-Raphson)
       |
       v
 [Phase 5: ML Risk] -->  Ranks events using XGBoost & computes SHAP values
       |
       v
 [Phase 6: Planner] -->  Synthesizes delta-v maneuvers & updates timeline.json
       |
       +------------------------------------+
                                            |
                                            v
                                     [timeline.json]
                                            |
                                            +-------------------+
                                            |                   |
                                            v                   v
                                     [Phase 7: Server]   [Phase 10: CLI/CI]
                                            |
                                            v
                                     [Phase 8: Web UI]
                                            ^
                                            |
                                     [Phase 9: SDR HW]  <-- Tracks active passes
```

### Phase 1: Foundation & Configuration
Phase 1 defines the environment, sets up directories, and centralizes physics and simulation constants in `config.py`.

```python
# Constants from config.py
PC_HIGH_RISK = 1e-4             # High-risk collision probability threshold
SCREEN_DISTANCE_KM = 5.0        # Screening volume radius
R_COARSE_KM = 455.0             # Broad-phase spatial partitioning radius
MAX_OBJECTS = 1500              # Maximum active satellites in catalog
PROPAGATION_DAYS = 7            # Propagation window duration
PROPAGATION_STEP_SECONDS = 60   # Time step size for propagation grid
```

These parameters define the data structure for the `timeline.json` file, allowing different modules to integrate against a shared schema.

### Phase 2: Catalog Data Ingestion & Curation
Phase 2 downloads orbital data from CelesTrak and filters it to compile a representative LEO catalog.

```
       +---------------------------------------------+
       |             Ingestion Filter                |
       +---------------------------------------------+
       | Eccentricity (e)   | < 0.05 (Circular)      |
       | Perigee Altitude   | 400 km - 600 km        |
       | Apogee Altitude    | 400 km - 600 km        |
       | Combined Limit     | 1,500 Spacecraft Max   |
       +---------------------------------------------+
```

This phase also injects the historical orbit data for Iridium-33 and Cosmos-2251, along with simulated debris fields, to ensure the collision scenarios are reproducible.

### Phase 3: High-Performance Vectorized SGP4 Propagation
Phase 3 propagates the trajectories of the curated satellite catalog over the simulation window.

```
                   TLE Catalog Array (Shape: N_sats)
                                  |
                                  v
                  Vectorized SatrecArray Initialization
                                  |
                                  v
                  Time Grid Execution (Shape: N_times)
                                  |
                  Vectorized sgp4.api.SatrecArray Propagation
                                  |
                                  v
                  State Trajectory Arrays (TEME Frame)
                 - Position: (N_sats, N_times, 3) -> positions.npy
                 - Velocity: (N_sats, N_times, 3) -> velocities.npy
```

Using vectorized operations avoids slow Python loops, reducing execution time for $1,500$ satellites over a $7$-day window to less than five seconds. The trajectory matrices are stored as float32 arrays in `positions.npy` and `velocities.npy` to optimize storage.

### Phase 4: Spatial Collision Screening & TCA Refinement
Phase 4 filters the cached trajectory data to detect close approaches.

```python
# Broad-phase spatial partitioning loop from conjunction/broadphase.py
from scipy.spatial import cKDTree

for step in range(N_times):
    positions_at_step = positions_matrix[:, step, :] # Shape: (N_sats, 3)
    tree = cKDTree(positions_at_step)
    
    # Identify pairs within R_COARSE_KM (455.0 km)
    broad_conjunctions = tree.query_pairs(r=455.0)
```

The system evaluates flagged pairs using a Newton-Raphson root-finding loop to calculate the exact TCA and minimum miss distance.

### Phase 5: Machine Learning Risk Classifier
Phase 5 trains a machine learning model to evaluate and rank close approach risks.

```
          Extract Features (miss, velocity, size)
                             |
                             v
                 Fit XGBoost Regressor Model
                             |
                             v
             Predict Collision Probability (Pc)
                             |
                             v
         Calculate SHAP Values & Attributions per Event
                             |
                             v
          Write Scores & Attributions to timeline.json
```

The system fits an XGBoost model on the calculated Foster 2D collision probabilities and computes SHAP values to explain the risk factors. The resulting model is saved to `models/risk_xgb.json` and its validation metrics are exported to `models/risk_metrics.json`.

### Phase 6: Agentic Maneuver Planner
Phase 6 evaluates high-risk conjunctions and calculates avoidance maneuvers.

```python
# Maneuver planning logic from agent/tools.py
def simulate_maneuver(event, maneuver_object_id, delta_v_m_s, burn_direction, lead_time_hours):
    miss_original = float(event["miss_distance_km"])
    t_days = float(lead_time_hours) / 24.0
    
    # Calculate drift separation using the growth model
    drift = DRIFT_KM_PER_MPS_PER_DAY * abs(delta_v_m_s) * t_days
    miss_new = miss_original + drift
    
    # Calculate the post-maneuver collision probability
    pc_new = rescreen(event, miss_new)
    
    return {
        "predicted_miss_km": round(miss_new, 2),
        "predicted_pc": pc_new,
        "delta_miss_km": round(drift, 2)
    }
```

The planner proposes along-track burns for high-risk events, evaluates the updated orbit parameters, and saves the recommendation data to the output timeline.

### Phase 7: Real-Time Flask + Socket.IO Backend Server
Phase 7 runs a Python web server that coordinates the simulation timeline and streams events to clients.

```
       +---------------------------------------------+
       |              API REST Routing               |
       +---------------------------------------------+
       | GET  | /api/catalog                         |
       | GET  | /api/events                          |
       | GET  | /api/recommendations                 |
       | GET  | /api/sdr/passes                      |
       | POST | /api/simulate_maneuver               |
       +---------------------------------------------+
```

The server uses WebSockets to stream clock ticks and conjunction alerts, running in async threading mode to ensure compatibility across different host platforms.

### Phase 8: CesiumJS 3D Web UI & React Dashboards
Phase 8 renders the simulation on a 3D Earth map within a React single-page application.

```
               PointPrimitiveCollection (CesiumJS)
                               |
            +------------------+------------------+
            |                                     |
            v                                     v
   Active Satellites                     Alert Satellites
  - Rendered as static green points     - Rendered as detailed Entities
  - Updated via Web Workers             - Displays orbital polylines
  - High framerate performance          - Highlights conjunction volumes
```

The application uses local, offline CesiumJS assets and runs coordinate transformations in Web Workers to ensure the rendering remains smooth even when displaying large catalogs.

### Phase 9: SDR Ground Station
Phase 9 manages the physical antenna tracking system and predicts satellite pass windows.

```
                   SGP4 Observer Pass Prediction
                                 |
                                 v
                Greenwich Sidereal Time Conversion
                                 |
                                 v
                Target Elevation & Azimuth Angles
                                 |
                                 v
              Serial Communication link (pyserial)
                                 |
                                 v
             Rotator Mount Positioning (Arduino Nano)
```

The tracking system uses observer coordinates defined in `config.py` to calculate pass windows, control micro-servos on the tracking mount, and process received signals using SatDump.

### Phase 10: Integration & Demo
Phase 10 provides a single command-line interface to build, test, and run the entire AstraShield platform.

```powershell
# Compile the pipeline and generate the golden timeline
python -m astrashield build

# Run verify scripts and the unit test suite
python -m astrashield verify
pytest tests/
```

This phase also configures the automated integration workflows defined in `.github/workflows/ci.yml`.

---

## 6. Machine Learning & Explainability Pipeline

The risk ranking system uses an XGBoost regressor to evaluate conjunction events. The model maps physical encounter features to log-scaled collision probabilities:

$$y = \log_{10}\left(\max\left(P_c, 10^{-12}\right)\right)$$

```
                       XGBoost Feature Mapping
                  +--------------------------------+
                  | Feature Vector X               |
                  | - miss_distance_km             |
                  | - rel_velocity_km_s            |
                  | - object_size                  |
                  +---------------+----------------+
                                  |
                                  v
                      [XGBoost Regressor Model]
                                  |
                                  v
                      Predicted Log-Probability
                                  |
                                  v
                   Converted Risk Score & Ranks
```

### Feature Extraction
For every flagged conjunction, the system extracts a three-dimensional feature vector:

1. **`miss_distance_km`**: The minimum separation distance calculated during the narrow-phase search.
2. **`rel_velocity_km_s`**: The relative velocity at TCA.
3. **`object_size`**: A combined size metric derived from the spacecraft types involved in the encounter.

```python
# Feature extraction logic from ml/features.py
def extract_features(event, catalog_lookup):
    pri = int(event["primary"])
    sec = int(event["secondary"])
    pri_entry = catalog_lookup.get(pri, {})
    sec_entry = catalog_lookup.get(sec, {})
    
    miss = float(event.get("miss_distance_km", 999.0))
    rel_v = float(event.get("relative_velocity_km_s", 0.0))
    
    # Calculate the mean size proxy based on spacecraft classification
    size_pri = object_size_proxy(pri_entry.get("object_type"))
    size_sec = object_size_proxy(sec_entry.get("object_type"))
    obj_size = (size_pri + size_sec) / 2.0
    
    return np.array([miss, rel_v, obj_size], dtype=np.float64)
```

### Model Performance Metrics
The trained model is saved to `models/risk_xgb.json`. During the build process, its performance is evaluated against holdout test sets:

- **Spearman Rank Correlation**: $\ge 0.85$, verifying that the model ranks relative risks accurately.
- **Precision at k (k=10)**: $\ge 0.95$, ensuring that the top-ranked hazards match the analytical calculations.
- **ROC Area Under Curve (AUC)**: $\ge 0.98$ for identifying high-risk events ($P_c \ge 10^{-4}$).

### Explainability via SHAP Values
The system calculates SHAP values to explain the model's predictions. This breaks down the risk score into the relative contribution of each feature:

$$\text{Risk Prediction} = \text{Baseline} + \phi_{\text{miss}} + \phi_{\text{velocity}} + \phi_{\text{size}}$$

These attributions are saved to the `shap` dictionary in the output timeline, allowing the UI to display feature contribution charts for each alert.

---

## 7. Agentic Maneuver Planner Engine

The maneuver planner evaluates flagged conjunctions and proposes mitigation maneuvers.

```
                              Flagged Conjunctions
                                       |
                                       v
                              Pc >= PC_HIGH_RISK?
                                  /         \
                                 /           \
                              Yes             No
                              /                 \
                             v                   v
                    [MANEUVER Routine]           [MONITOR Routine]
                    - Propose delta-v burn       - Recommend no burn
                    - Recalculate orbit path     - Keep original path
                    - Verify new Pc < threshold
```

### Avoidance Burn Calculation
For high-risk conjunctions, the planner calculates a mitigation burn:

1. **Spacecraft Selection**: Selects the active satellite (preferring operational assets like Iridium-33) to perform the maneuver.
2. **Impulse Calculation**: Proposes an along-track burn of $\Delta v = 0.05\text{ m/s}$ applied $18\text{ hours}$ before TCA.
3. **Trajectory Drift**: Calculates the updated separation distance at TCA:

$$d_{\text{new}} = d_{\text{miss}} + \text{DRIFT\_KM\_PER\_MPS\_PER\_DAY} \times |\Delta v| \times \left( \frac{\Delta t_{\text{hours}}}{24} \right)$$

4. **Rescreening**: Re-evaluates the collision probability using the new separation distance. If the risk is successfully mitigated, the planner appends the recommendation details to `timeline.json`.

---

## 8. Flask + Socket.IO Backend Architecture

The backend serves the simulation timeline and streams real-time updates to clients using WebSockets.

```
                        +----------------------------+
                        |        Flask Server        |
                        +-------------+--------------+
                                      |
                 +--------------------+--------------------+
                 |                                         |
                 v                                         v
         [REST API Endpoints]                    [Socket.IO Stream]
         - Serves catalog TLEs                   - Broadcasts simulation clock
         - Serves conjunction lists              - Streams real-time alerts
         - Responds to simulation requests       - Syncs client clock
```

### Endpoint Implementations
- **`/api/catalog`**: Returns the list of active satellites in the catalog.
- **`/api/events`**: Returns all detected close approach events.
- **`/api/recommendations`**: Returns the list of calculated maneuver recommendations.
- **`/api/simulate_maneuver`**: A POST endpoint that allows users to test custom burn parameters and returns the recalculated collision probability.

### WebSocket Communication Lifecycle
The server uses WebSockets to synchronize the simulation clock across connected clients:

1. **Clock Tick**: Periodically broadcasts the current simulation timestamp:
   ```json
   { "utc": "2026-06-14T07:10:00Z", "multiplier": 1.0 }
   ```
2. **Conjunction Trigger**: Pushed when the simulation clock reaches the time of a close approach:
   ```json
   { "event_id": "evt-0000", "primary": 22675, "secondary": 24946, "miss_distance_km": 0.28 }
   ```
3. **Maneuver Update**: Broadcasts updated orbit parameters when a user simulates a custom burn.

---

## 9. CesiumJS 3D Globe Visualization Engine

The visualization interface uses CesiumJS to display the 3D simulation.

```
                      CesiumJS Visualization Pipeline
                                     |
               +---------------------+---------------------+
               |                                           |
               v                                           v
      Point Primitive Collection                  Entity Orbit Paths
     - Renders background catalog                - Highlights alert objects
     - High performance rendering                - Renders ECI orbit polylines
     - Updated using Web Workers                 - Displays collision volumes
```

### Performance Optimization
To render $1,500$ satellites smoothly, the application divides objects into two display layers:

1. **Background Catalog**: Rendered as simple point primitives using a `PointPrimitiveCollection` to maintain high rendering framerates.
2. **Alert Objects**: Rendered as detailed Entities, showing orbital paths and color-coded collision volumes.

### Coordinate Conversion Loop
To prevent orbital paths from smearing as the Earth rotates, positions are converted from the inertial (ECI) frame to the fixed (ECEF) frame at each frame update:

```javascript
scene.postUpdate.addEventListener(function(scene, time) {
    const icrfToFixedMatrix = Cesium.Transforms.computeIcrfToFixedMatrix(time);
    if (Cesium.defined(icrfToFixedMatrix)) {
        satellites.forEach(satellite => {
            // Transform ECI coordinate vector to ECEF display position
            Cesium.Matrix3.multiplyByVector(
                icrfToFixedMatrix, 
                satellite.eciPosition, 
                satellite.primitive.position
            );
        });
    }
});
```

---

## 10. SDR Ground Station & Hardware Track

The ground station track manages the hardware systems used to track satellites and receive live RF transmissions.

```
                           SDR Receiver Signal Chain
                                       |
                +----------------------+----------------------+
                |                                             |
                v                                             v
        [Antenna Station]                              [RF PCB Board]
        - Tuning frequency: 137.9 MHz                  - Low Noise Amplifier (LNA)
        - Circular Polarization (RHCP)                 - SAW Bandpass Filter
        - Coaxial feedline                             - Powered via Bias-Tee
                                       |
                                       +----------------------+
                                                              |
                                                              v
                                                    [Demodulation & PC]
                                                    - RTL-SDR blog V4
                                                    - SatDump LRPT Decoder
```

### RF Front-End Board Schematic
The custom PCB includes a Low Noise Amplifier (LNA) and a SAW bandpass filter to isolate and amplify satellite transmissions:

```
 Bias-Tee Power Feed (5V DC from RTL-SDR Coaxial Cable)
                       |
                       v
 RF IN  ---> [ LNA Stage ] ---> [ SAW Filter ] ---> [ LNA Stage ] ---> RF OUT
 (QFH)       (Amplifies weak     (Filters out       (Secondary        (To Receiver)
              RF signal)          interference)      amplification)
```

- **SAW Filter**: Centered at $137.9\text{ MHz}$ with a $3\text{ MHz}$ bandwidth to block external radio interference.
- **LNA**: Provides $18\text{ dB}$ of amplification at the antenna feed point to maximize signal quality.

### Alt-Azimuth Servo Rotator Control
The rotator mount uses two micro-servos driven by an Arduino Nano to point the antenna at passing satellites:

```
  Azimuth Drive Servo                           Elevation Drive Servo
  - Rotates azimuth axis (0 to 360 deg)         - Tilts elevation axis (0 to 90 deg)
  - Controlled by PWM Pin 9                     - Controlled by PWM Pin 10
```

The Arduino runs firmware that parses target positioning commands received over the serial interface:

```cpp
#include <Servo.h>

Servo azimuthServo;
Servo elevationServo;

void setup() {
  Serial.begin(9600);
  azimuthServo.attach(9);
  elevationServo.attach(10);
}

void loop() {
  if (Serial.available() > 0) {
    // Parse positioning command format: "AZ:180.0,EL:45.0"
    String command = Serial.readStringUntil('\n');
    float azimuth = parseValue(command, "AZ:");
    float elevation = parseValue(command, "EL:");
    
    // Map angles to servo control steps
    azimuthServo.write(map(azimuth, 0.0, 360.0, 0, 180));
    elevationServo.write(elevation);
  }
}
```

---

## 11. Installation & Setup Guide

### Python Environment Installation
Set up a Python virtual environment and install the required dependencies:

```powershell
# Clone the repository
git clone https://github.com/username/AstraShield.git
cd AstraShield

# Initialize and activate the virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### Static CesiumJS Asset Bundle Configuration
The 3D globe visualization requires local CesiumJS static assets to run offline. Run the configuration script to download and unpack the bundle:

```powershell
# Runs the Cesium setup script
powershell -ExecutionPolicy Bypass -File scripts/setup_cesium.ps1
```

This downloads and extracts the Cesium library to `web/assets/cesium/`.

### Building and Serving the Project
Run the command-line interface to compile the simulation data and launch the local server:

```powershell
# 1. Compile the simulation timeline
python -m astrashield build

# 2. Run unit tests and verify the output timeline
python -m astrashield verify
pytest tests/

# 3. Launch the web server
python -m server
```

Open a web browser and navigate to `http://127.0.0.1:5000` to access the interface.

---

## 12. Operational Runbooks & Demo Scenarios

### Scenario A: Crowded LEO Orbit Simulation
- **Goal**: Demonstrate SGP4 propagation and broad-phase spatial partitions running on a large catalog.
- **Execution**: Run `python -m astrashield build` to propagate the full database of $1,500$ satellites over a $7\text{ day}$ period. Launch the server and check the performance panel in the web interface to verify the rendering framerate.

### Scenario B: Historical Iridium-Cosmos Conjunction
- **Goal**: Model the 2009 collision between Iridium-33 and Cosmos-2251.
- **Execution**: The build script automatically injects the historical pre-collision TLE coordinates. 
  1. Open the **Mission Control Dashboard**.
  2. Locate event **`evt-0000`** in the list.
  3. The interface will highlight the intersection point in red, displaying the predicted $0.28\text{ km}$ miss distance and the corresponding XGBoost risk classification.

```
               Iridium-Cosmos Injected Conjunction
               +-----------------------------------------+
               | Attribute            | Value            |
               +----------------------+------------------+
               | Primary Object ID    | 22675 (COSMOS)   |
               | Secondary Object ID  | 24946 (IRIDIUM)  |
               | Miss Distance (TCA)  | 0.28 km          |
               | Collision Risk Score | HIGH (Pc = 5e-4) |
               +-----------------------------------------+
```

### Scenario C: Avoidance Maneuver Planning
- **Goal**: Simulate an along-track burn to mitigate a flagged collision risk.
- **Execution**: 
  1. Navigate to the **Maneuver Planner Panel** for the Iridium-Cosmos conjunction.
  2. Click the **`Simulate Maneuver`** button to apply the recommended delta-v burn parameters ($\Delta v = 0.05\text{ m/s}$ applied $18\text{ hours}$ before TCA).
  3. The system will run the rescreening calculations, showing the updated trajectory path in green, an increased miss distance of $10.03\text{ km}$, and a reduced collision probability ($P_c = 1.87 \times 10^{-7}$), which falls safely below the high-risk threshold.

---

## 13. Architectural Risk Register & Mitigation Strategy

The following table lists the risk register used to manage project scope and technical challenges:

| Risk | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Simulating Large Catalogs** | High | Replaced individual Entity objects in Cesium with a unified `PointPrimitiveCollection` to maintain target framerates. |
| **Offline Performance** | High | Configured local, tokenless base maps in Cesium to prevent rendering failures when disconnected from the internet. |
| **API Network Failures** | Medium | Configured the build pipeline to use locally cached, pre-computed LLM traces when generating the timeline file. |
| **Live Pass Failures** | Medium | Configured the ground station pipeline to pre-record raw IQ signals, allowing the system to demonstrate decoding functionality offline. |
| **Windows Driver Issues** | Low | Pin Flask-SocketIO to run in async threading mode to avoid compatibility issues on Windows hosts. |

---

## 14. Limitations & Future Upgrades

1. **Covariance Approximation**: TLE datasets do not provide true position uncertainties, requiring the system to estimate covariance values. Implementing real-time covariance estimation algorithms would improve probability calculations.
2. **Simplified Maneuver Models**: The planner uses an impulsive along-track drift model. Upgrading to numerical integrations that model continuous, low-thrust burns would improve simulation accuracy for electric propulsion systems.
3. **Hardware Angular Accuracy**: The SG90 tracking servos have an angular accuracy of $\pm 1.0^{\circ}$. Replacing these with high-resolution stepper motors would improve satellite tracking precision.

---

## 15. License & Attributions

- **Code License**: Licensed under the open-source MIT License. See the `LICENSE` file for details.
- **CesiumJS**: Licensed under the Apache 2.0 License.
- **satellite.js**: Licensed under the MIT License.
- **sgp4 Python Library**: Licensed under the MIT License.
- **TLE Data Sources**: Orbital catalogs provided courtesy of CelesTrak.
