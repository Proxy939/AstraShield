import os
import re

PHASES = [
    {
        "dir": "phase_1_foundation_configuration",
        "title": "Phase 01: Pre-Launch (Foundation)",
        "icon": "settings",
        "status": "CONFIGURED",
        "description": "Establishes baseline coordinate systems (ECEF, ECI), environment settings, and local database fixtures for collision-avoidance telemetry. Validates core configurations and ensures system integrity prior to sensor data ingestion.",
        "extra_telemetry": "<div>&gt; BASE_COORDS: ECEF/ECI WGS84</div>\n<div>&gt; ENV_VARS: ASTRASHIELD_SECRET_KEY=LOADED</div>\n<div>&gt; CONFIG_VALIDATION: OK</div>\n<div>&gt; SYS_INTEGRITY: 1.0</div>",
        "metrics": [
            {"val": "ECEF/ECI", "label": "Coordinate Frames"},
            {"val": "12", "label": "Configs Loaded"},
            {"val": "PASS", "label": "Security Audit"},
            {"val": "100%", "label": "Integrity Check"}
        ]
    },
    {
        "dir": "phase_2_data_ingestion_curation",
        "title": "Phase 02: Ascent (Data Ingestion)",
        "icon": "download",
        "status": "INGESTING",
        "description": "Ingests real-time space catalog data from CelesTrak (GP, SATCAT, SOCRATES feeds). Standardizes raw TLE (Two-Line Element) formats and builds the local orbital repository.",
        "extra_telemetry": "<div>&gt; SOURCE: CelesTrak GP API</div>\n<div>&gt; RAW_TLE_FORMAT: TLE_2LINE</div>\n<div>&gt; INGESTION_RATE: 1.2 MB/s</div>\n<div>&gt; DB_WRITE_SUCCESS: 100%</div>",
        "metrics": [
            {"val": "3", "label": "Active Feeds"},
            {"val": "1.2MB/s", "label": "Data Rate"},
            {"val": "100%", "label": "DB Sync Rate"},
            {"val": "24591", "label": "Cataloged Sats"}
        ]
    },
    {
        "dir": "phase_3_orbit_propagation",
        "title": "Phase 03: Injection (Orbit Propagation)",
        "icon": "hub",
        "status": "PROPAGATING",
        "description": "Executes physical orbit propagation utilizing the standard SGP4/SDP4 models. Translates TLE parameters to instant ECI position and velocity vectors at specific timestamps.",
        "extra_telemetry": "<div>&gt; MODEL: SGP4/SDP4 Propagator</div>\n<div>&gt; ACTIVE_SATS: 1500</div>\n<div>&gt; CALCULATION_LATENCY: 0.12ms</div>\n<div>&gt; TIME_STEP: 10.0s</div>",
        "metrics": [
            {"val": "SGP4", "label": "Physics Model"},
            {"val": "1500", "label": "Propagated Sats"},
            {"val": "0.12ms", "label": "Avg Latency"},
            {"val": "10.0s", "label": "Time Step"}
        ]
    },
    {
        "dir": "phase_4_conjunction_detection",
        "title": "Phase 04: Deployment (Conjunction Detection)",
        "icon": "radar",
        "status": "MONITORING",
        "description": "Runs a broadphase filter to quickly identify close approaches within a 7-day window. Refines candidates to detect exact Time of Closest Approach (TCA) and calculate the minimum miss distance.",
        "extra_telemetry": "<div>&gt; BOUNDING_BOX: 50.0km (LEO)</div>\n<div>&gt; COLLISION_RADIUS: 200m</div>\n<div>&gt; BROADPHASE_CANDIDATES: 124</div>\n<div>&gt; REFINED_EVENTS: 6</div>",
        "metrics": [
            {"val": "50.0km", "label": "LEO Threshold"},
            {"val": "200m", "label": "Cull Radius"},
            {"val": "124", "label": "Candidates"},
            {"val": "6", "label": "Refined Events"}
        ]
    },
    {
        "dir": "phase_5_ml_collision_risk_prediction",
        "title": "Phase 05: Station-Keep (ML Collision Risk)",
        "icon": "psychology",
        "status": "EVALUATING",
        "description": "Computes high-accuracy probability of collision utilizing an XGBoost model. Generates explainable SHAP (SHapley Additive exPlanations) values to attribute collision risk to specific orbital parameters.",
        "extra_telemetry": "<div>&gt; MODEL: XGBoost Classifier v2</div>\n<div>&gt; FEATURES_EVALUATED: 14</div>\n<div>&gt; SHAP_ATTRIBUTION: ACTIVE</div>\n<div>&gt; MODEL_ACCURACY: 99.2%</div>",
        "metrics": [
            {"val": "XGBoost v2", "label": "Model Engine"},
            {"val": "14", "label": "Features Eval"},
            {"val": "99.2%", "label": "Model Accuracy"},
            {"val": "Active", "label": "SHAP Attrib"}
        ]
    },
    {
        "dir": "phase_6_agentic_maneuver_planner",
        "title": "Phase 06: Conjunction (Agentic Planner)",
        "icon": "smart_toy",
        "status": "PLANNING",
        "description": "An autonomous AI planner that evaluates high-risk conjunction events and proposes safe, fuel-efficient avoidance maneuvers. Generates rationales for maneuver direction and burn timings.",
        "extra_telemetry": "<div>&gt; SOLVER: Maneuver Planner v1</div>\n<div>&gt; OPTIMIZATION: Fuel-Optimal Delta-V</div>\n<div>&gt; burn_directions: ['along-track', 'cross-track']</div>\n<div>&gt; CONVERGENCE: SUCCESS (0.05m/s)</div>",
        "metrics": [
            {"val": "Planner v1", "label": "Maneuver Solver"},
            {"val": "0.05m/s", "label": "Burn Delta-V"},
            {"val": "98.7%", "label": "Fuel Efficiency"},
            {"val": "SUCCESS", "label": "Convergence"}
        ]
    },
    {
        "dir": "phase_7_backend_real_time_monitor",
        "title": "Phase 07: Avoidance (Backend Server)",
        "icon": "lan",
        "status": "LIVE",
        "description": "The Flask + Socket.IO backend service. Manages the REST API endpoints and pushes real-time clock synchronization, SDR passes, and maneuver simulations to the frontend dashboard.",
        "extra_telemetry": "<div>&gt; FRAMEWORK: Flask 3.0.3</div>\n<div>&gt; SOCKET_MODE: Threading</div>\n<div>&gt; CONCURRENCY: Nominal</div>\n<div>&gt; REST_ENDPOINTS: ['/api/catalog', '/api/events']</div>",
        "metrics": [
            {"val": "Flask 3.0.3", "label": "Web Engine"},
            {"val": "Threaded", "label": "Socket Mode"},
            {"val": "8053B", "label": "API Payload"},
            {"val": "Nominal", "label": "Concurrency"}
        ]
    },
    {
        "dir": "phase_8_collision_impact_view_simulation",
        "title": "Phase 08: Collision Impact Simulation",
        "icon": "explosion",
        "status": "SIMULATING",
        "description": "Visualizes the physical effects and debris cloud propagation in the event of an orbital collision. Simulates spatial distribution of fragments in WGS84 coordinates over time.",
        "extra_telemetry": "<div>&gt; DEBRIS_CLOUD_PROPAGATION: SGP4</div>\n<div>&gt; FRAGMENTS_TRACKED: 500</div>\n<div>&gt; DEBRIS_ESTIMATION: NASA Standard breakup model</div>",
        "metrics": [
            {"val": "500", "label": "Fragments Tracked"},
            {"val": "NASA Std", "label": "Breakup Model"},
            {"val": "14.7km/s", "label": "Impact Speed"},
            {"val": "Active", "label": "Simulation"}
        ]
    },
    {
        "dir": "phase_9_sdr_ground_station_monitor",
        "title": "Phase 09: Recovery (SDR Ground Station)",
        "icon": "settings_input_antenna",
        "status": "RECEIVING",
        "description": "Monitors the live SDR (Software-Defined Radio) ground station. Predicts upcoming passes for active satellites (e.g. ISS) and displays live signal reception metrics and elevational coordinates.",
        "extra_telemetry": "<div>&gt; HARDWARE: Custom SDR ground station</div>\n<div>&gt; BANDWIDTH: 145.8 MHz (VHF)</div>\n<div>&gt; ELEVATION_THRESHOLD: 15.0 deg</div>\n<div>&gt; SIGNAL_STRENGTH: Nominal</div>",
        "metrics": [
            {"val": "145.8MHz", "label": "VHF Bandwidth"},
            {"val": "15.0°", "label": "Min Elevation"},
            {"val": "SDR v2", "label": "Hardware build"},
            {"val": "Nominal", "label": "Signal Strength"}
        ]
    },
    {
        "dir": "phase_10_integration_demo_dashboard",
        "title": "Phase 10: EOL (Integration Demo)",
        "icon": "dashboard",
        "status": "INTEGRATED",
        "description": "The end-to-end integration demo dashboard. Aggregates data from all prior phases into a single cohesive control surface, demonstrating complete space domain awareness and safety mitigation.",
        "extra_telemetry": "<div>&gt; PIPELINE: Ingest -&gt; Propagate -&gt; Detect -&gt; Mitigate</div>\n<div>&gt; INTEGRATION_TEST: PASS (10/10 gates)</div>\n<div>&gt; DEMO_CLOCK: SYNCED</div>",
        "metrics": [
            {"val": "10/10", "label": "Pipeline Gates"},
            {"val": "PASS", "label": "Integration Test"},
            {"val": "Synced", "label": "Demo Clock"},
            {"val": "Nominal", "label": "Overall Status"}
        ]
    }
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html class="dark" lang="en">
<head>
  <meta charset="utf-8"/>
  <meta content="width=device-width, initial-scale=1.0" name="viewport"/>
  <title>{title} — AstraShield</title>
  <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
  <link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;600;700&family=Inter:wght@400;600&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet"/>
  <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" rel="stylesheet"/>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          colors: {{
            'surface': '#131318',
            'surface-container': '#1f1f25',
            'surface-container-low': '#1b1b20',
            'surface-container-highest': '#35343a',
            'on-surface': '#e4e1e9',
            'on-surface-variant': '#c7c4d6',
            'outline-variant': '#464554',
            'primary': '#c1c1ff',
            'primary-container': '#8283ff',
            'cyber-lime': '#ccff00',
            'pulsar-red': '#ff3333',
            'solar-orange': '#ff8c00',
            'surface-tint': '#c1c1ff',
          }},
          fontFamily: {{
            'body-md': ['Inter', 'system-ui', 'sans-serif'],
            'telemetry-data': ['JetBrains Mono', 'ui-monospace', 'monospace'],
            'status-label': ['JetBrains Mono', 'ui-monospace', 'monospace'],
          }}
        }}
      }}
    }}
  </script>
  <style>
    .glass-panel {{
      background-color: rgba(232, 232, 255, 0.06);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border: 1px solid rgba(122, 122, 255, 0.25);
    }}
    .grid-bg {{
      background-size: 40px 40px;
      background-image:
        linear-gradient(to right, rgba(145, 143, 160, 0.04) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(145, 143, 160, 0.04) 1px, transparent 1px);
    }}
    @keyframes blink {{ 0%,100%{{opacity:1}} 50%{{opacity:0.2}} }}
    .blink {{ animation: blink 1.4s infinite; }}
    @keyframes slide-up {{ from{{transform:translateY(6px);opacity:0}} to{{transform:translateY(0);opacity:1}} }}
    .telem {{ animation: slide-up 0.3s ease both; }}
    @keyframes ticker {{ from{{transform:translateY(0)}} to{{transform:translateY(-50%)}} }}
    .ticker-inner {{ animation: ticker 18s linear infinite; }}
  </style>
</head>
<body class="bg-surface text-on-surface h-screen w-screen overflow-hidden flex flex-col">

  <!-- TOP BAR -->
  <header class="flex-shrink-0 h-14 flex items-center justify-between px-6 bg-surface-container/80 backdrop-blur border-b border-outline-variant/30 z-50">
    <div class="flex items-center gap-3">
      <a href="{back_url}" class="flex items-center gap-2 text-primary hover:text-white transition-colors">
        <span class="material-symbols-outlined text-[18px]">arrow_back</span>
        <span class="font-mono text-[10px] tracking-widest uppercase opacity-70">Mission Control</span>
      </a>
      <span class="text-outline-variant">|</span>
      <span class="font-mono text-[10px] tracking-widest uppercase text-cyber-lime">{title}</span>
    </div>
    <div class="flex items-center gap-4">
      <span class="w-2 h-2 rounded-full bg-cyber-lime blink"></span>
      <span class="font-mono text-[10px] text-on-surface-variant uppercase">LIVE FEED</span>
      <span class="font-mono text-[11px] text-primary" id="phase-clock"></span>
    </div>
  </header>

  <!-- BODY: sidebar + content -->
  <div class="flex flex-1 overflow-hidden">

    <!-- LEFT SIDEBAR: Phase Navigation -->
    <nav class="w-52 flex-shrink-0 bg-surface-container-low/70 border-r border-outline-variant/20 flex flex-col py-3 overflow-y-auto">
      <div class="px-3 mb-3">
        <span class="font-mono text-[9px] uppercase tracking-widest text-on-surface-variant">Phases</span>
      </div>

      <a href="{link_ph1}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">settings</span>Ph01 Foundation
      </a>
      <a href="{link_ph2}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">download</span>Ph02 Ingestion
      </a>
      <a href="{link_ph3}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">hub</span>Ph03 Propagation
      </a>
      <a href="{link_ph4}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">radar</span>Ph04 Conjunction
      </a>
      <a href="{link_ph5}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">psychology</span>Ph05 ML Risk
      </a>
      <a href="{link_ph6}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">smart_toy</span>Ph06 Planner
      </a>
      <a href="{link_ph7}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">lan</span>Ph07 Backend
      </a>
      <a href="{link_ph8}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">public</span>Ph08 Globe
      </a>
      <a href="{link_ph8b}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">explosion</span>Ph08b Impact
      </a>
      <a href="{link_ph9}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">settings_input_antenna</span>Ph09 SDR
      </a>
      <a href="{link_ph10}" class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50 hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">dashboard</span>Ph10 Demo
      </a>
    </nav>

    <!-- RIGHT: Dashboard grid -->
    <main class="flex-1 overflow-auto p-6 grid-bg">
      <div class="grid grid-cols-1 xl:grid-cols-3 gap-6 h-full items-start">

        <!-- Left column: Status & Metrics -->
        <div class="xl:col-span-2 flex flex-col gap-6">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            
            <!-- STATUS PANEL -->
            <div class="glass-panel rounded-lg p-5 flex flex-col relative overflow-hidden">
              <div class="absolute left-0 top-0 bottom-0 w-1 bg-cyber-lime"></div>
              <div class="flex justify-between items-start mb-3 pl-2">
                <h2 class="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant">System Status</h2>
                <span class="bg-cyber-lime/20 text-cyber-lime px-2 py-0.5 rounded font-mono text-[9px] uppercase blink">{status}</span>
              </div>
              <p class="text-xs text-on-surface-variant mb-4 pl-2 leading-relaxed">{description}</p>
              <div class="space-y-2 pl-2 font-mono text-[11px] border-t border-outline-variant/20 pt-4">
                <div class="flex justify-between"><span class="text-on-surface-variant">Status Code</span><span class="text-cyber-lime">{status}</span></div>
                <div class="flex justify-between"><span class="text-on-surface-variant">Engine Integrity</span><span class="text-primary">PASS</span></div>
                <div class="flex justify-between"><span class="text-on-surface-variant">Telemetry Mode</span><span class="text-primary">Nominal</span></div>
              </div>
            </div>

            <!-- KEY METRICS PANEL -->
            <div class="glass-panel rounded-lg p-5 flex flex-col gap-4">
              <h2 class="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant">Key Metrics</h2>
              <div class="grid grid-cols-2 gap-4">
                <div class="bg-surface-container rounded p-3 text-center border border-outline-variant/10">
                  <div class="font-mono text-lg text-cyber-lime" id="metric-1">0</div>
                  <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">{metric1_lbl}</div>
                </div>
                <div class="bg-surface-container rounded p-3 text-center border border-outline-variant/10">
                  <div class="font-mono text-lg text-solar-orange" id="metric-2">0</div>
                  <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">{metric2_lbl}</div>
                </div>
                <div class="bg-surface-container rounded p-3 text-center border border-outline-variant/10">
                  <div class="font-mono text-lg text-primary" id="metric-3">0</div>
                  <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">{metric3_lbl}</div>
                </div>
                <div class="bg-surface-container rounded p-3 text-center border border-outline-variant/10">
                  <div class="font-mono text-lg text-cyber-lime" id="metric-4">0</div>
                  <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">{metric4_lbl}</div>
                </div>
              </div>
            </div>

          </div>

          <!-- LIVE TELEMETRY FEED -->
          <div class="glass-panel rounded-lg p-5 flex flex-col relative overflow-hidden h-[240px]">
            <div class="absolute left-0 top-0 bottom-0 w-1 bg-primary"></div>
            <h2 class="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant mb-4 pl-2">
              Live Telemetry Feed
            </h2>
            <div class="flex-1 overflow-hidden relative font-mono text-[10px] pl-2 border border-outline-variant/10 bg-surface-container/30 rounded p-3">
              <div class="ticker-inner space-y-1.5">
                {extra_telemetry}
                {extra_telemetry}
              </div>
            </div>
          </div>
        </div>

        <!-- Right column: Design Reference -->
        <div class="glass-panel rounded-lg overflow-hidden flex flex-col gap-2">
          <div class="p-3 border-b border-outline-variant/20 flex justify-between items-center bg-surface-container-low/40">
            <span class="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant">Design Reference</span>
            <span class="bg-primary/20 text-primary px-1.5 py-0.5 rounded font-mono text-[9px] uppercase">Mockup</span>
          </div>
          <div class="p-3">
            <img src="screen.png" alt="Design Reference Preview" class="w-full h-auto opacity-70 hover:opacity-100 transition-opacity rounded border border-outline-variant/20 shadow-lg" onerror="this.parentElement.innerHTML='<div class=\\'p-8 text-center font-mono text-xs text-on-surface-variant\\'>Preview screenshot omitted or loading.</div>'">
          </div>
        </div>

      </div>
    </main>
  </div>

  <script>
    // Active nav highlight
    const p = location.pathname;
    document.querySelectorAll('.nav-link').forEach(a => {{
      const href = a.getAttribute('href') || '';
      const seg = href.split('/').filter(Boolean).pop();
      if (seg && p.includes(seg)) {{
        a.classList.add('bg-surface-container-highest', 'text-cyber-lime', 'border-l-2', 'border-cyber-lime', 'pl-4');
        a.classList.remove('text-on-surface-variant');
      }}
    }});

    // Live clock
    setInterval(() => {{
      const el = document.getElementById('phase-clock');
      if (el) el.textContent = new Date().toISOString().slice(0, 19) + 'Z';
    }}, 1000);

    // Count-up helper
    function countUp(id, target, decimals, suffix, duration) {{
      const el = document.getElementById(id);
      if (!el) return;
      const start = performance.now();
      const targetVal = parseFloat(target) || 0;
      const step = (now) => {{
        const t = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - t, 3);
        const val = targetVal * eased;
        el.textContent = decimals ? val.toFixed(decimals) + suffix : Math.floor(val) + suffix;
        if (t < 1) requestAnimationFrame(step);
      }};
      requestAnimationFrame(step);
    }}

    // Trigger animations
    setTimeout(() => {{
      countUp('metric-1', '{m1_val}', {m1_dec}, '{m1_suf}', 1000);
      countUp('metric-2', '{m2_val}', {m2_dec}, '{m2_suf}', 1200);
      countUp('metric-3', '{m3_val}', {m3_dec}, '{m3_suf}', 1400);
      countUp('metric-4', '{m4_val}', {m4_dec}, '{m4_suf}', 1600);
    }}, 200);
  </script>
</body>
</html>
"""

def generate_screens():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 1. Generate screens for BOTH directories
    web_screens_dir = os.path.join(repo_root, "web", "assets", "screens")
    frontend_screens_dir = os.path.join(repo_root, "frontend of astrashield")
    
    for phase in PHASES:
        # Extract metrics values
        m1 = phase["metrics"][0]
        m2 = phase["metrics"][1]
        m3 = phase["metrics"][2]
        m4 = phase["metrics"][3]
        
        # Helper to parse number, decimal places, and suffix
        def parse_metric(m):
            val_str = m["val"]
            # match number (float or int)
            num_match = re.search(r'([0-9\.,]+)', val_str)
            if num_match:
                num_part = num_match.group(1).replace(',', '')
                suffix_part = val_str.replace(num_match.group(1), '')
                decimals = 1 if '.' in num_part else 0
                return num_part, decimals, suffix_part
            return "0", 0, val_str

        m1_val, m1_dec, m1_suf = parse_metric(m1)
        m2_val, m2_dec, m2_suf = parse_metric(m2)
        m3_val, m3_dec, m3_suf = parse_metric(m3)
        m4_val, m4_dec, m4_suf = parse_metric(m4)

        # Build paths for web
        web_link_ph1 = "../phase_1_foundation_configuration/index.html"
        web_link_ph2 = "../phase_2_data_ingestion_curation/index.html"
        web_link_ph3 = "../phase_3_orbit_propagation/index.html"
        web_link_ph4 = "../phase_4_conjunction_detection/index.html"
        web_link_ph5 = "../phase_5_ml_collision_risk_prediction/index.html"
        web_link_ph6 = "../phase_6_agentic_maneuver_planner/index.html"
        web_link_ph7 = "../phase_7_backend_real_time_monitor/index.html"
        web_link_ph8 = "../../../cesium/code.html"
        web_link_ph8b = "../phase_8_collision_impact_view_simulation/index.html"
        web_link_ph9 = "../phase_9_sdr_ground_station_monitor/index.html"
        web_link_ph10 = "../phase_10_integration_demo_dashboard/index.html"

        # Format template for web
        web_content = HTML_TEMPLATE.format(
            title=phase["title"],
            icon=phase["icon"],
            status=phase["status"],
            description=phase["description"],
            extra_telemetry=phase["extra_telemetry"],
            back_url="../../../cesium/code.html",
            link_ph1=web_link_ph1,
            link_ph2=web_link_ph2,
            link_ph3=web_link_ph3,
            link_ph4=web_link_ph4,
            link_ph5=web_link_ph5,
            link_ph6=web_link_ph6,
            link_ph7=web_link_ph7,
            link_ph8=web_link_ph8,
            link_ph8b=web_link_ph8b,
            link_ph9=web_link_ph9,
            link_ph10=web_link_ph10,
            metric1_lbl=m1["label"],
            metric2_lbl=m2["label"],
            metric3_lbl=m3["label"],
            metric4_lbl=m4["label"],
            m1_val=m1_val, m1_dec=m1_dec, m1_suf=m1_suf,
            m2_val=m2_val, m2_dec=m2_dec, m2_suf=m2_suf,
            m3_val=m3_val, m3_dec=m3_dec, m3_suf=m3_suf,
            m4_val=m4_val, m4_dec=m4_dec, m4_suf=m4_suf
        )

        web_phase_dir = os.path.join(web_screens_dir, phase["dir"])
        os.makedirs(web_phase_dir, exist_ok=True)
        web_html_path = os.path.join(web_phase_dir, "index.html")
        with open(web_html_path, "w", encoding="utf-8") as f:
            f.write(web_content)
        print(f"Created web interface for {phase['title']} at {web_html_path}")

        # Build paths for frontend of astrashield
        fe_link_ph1 = "../phase_1_foundation_configuration/index.html"
        fe_link_ph2 = "../phase_2_data_ingestion_curation/index.html"
        fe_link_ph3 = "../phase_3_orbit_propagation/index.html"
        fe_link_ph4 = "../phase_4_conjunction_detection/index.html"
        fe_link_ph5 = "../phase_5_ml_collision_risk_prediction/index.html"
        fe_link_ph6 = "../phase_6_agentic_maneuver_planner/index.html"
        fe_link_ph7 = "../phase_7_backend_real_time_monitor/index.html"
        fe_link_ph8 = "../phase_8_3d_visualization_cesiumjs_sync_navigation/code.html"
        fe_link_ph8b = "../phase_8_collision_impact_view_simulation/index.html"
        fe_link_ph9 = "../phase_9_sdr_ground_station_monitor/index.html"
        fe_link_ph10 = "../phase_10_integration_demo_dashboard/index.html"

        # Format template for frontend
        fe_content = HTML_TEMPLATE.format(
            title=phase["title"],
            icon=phase["icon"],
            status=phase["status"],
            description=phase["description"],
            extra_telemetry=phase["extra_telemetry"],
            back_url="../phase_8_3d_visualization_cesiumjs_sync_navigation/code.html",
            link_ph1=fe_link_ph1,
            link_ph2=fe_link_ph2,
            link_ph3=fe_link_ph3,
            link_ph4=fe_link_ph4,
            link_ph5=fe_link_ph5,
            link_ph6=fe_link_ph6,
            link_ph7=fe_link_ph7,
            link_ph8=fe_link_ph8,
            link_ph8b=fe_link_ph8b,
            link_ph9=fe_link_ph9,
            link_ph10=fe_link_ph10,
            metric1_lbl=m1["label"],
            metric2_lbl=m2["label"],
            metric3_lbl=m3["label"],
            metric4_lbl=m4["label"],
            m1_val=m1_val, m1_dec=m1_dec, m1_suf=m1_suf,
            m2_val=m2_val, m2_dec=m2_dec, m2_suf=m2_suf,
            m3_val=m3_val, m3_dec=m3_dec, m3_suf=m3_suf,
            m4_val=m4_val, m4_dec=m4_dec, m4_suf=m4_suf
        )

        frontend_phase_dir = os.path.join(frontend_screens_dir, phase["dir"])
        os.makedirs(frontend_phase_dir, exist_ok=True)
        frontend_html_path = os.path.join(frontend_phase_dir, "index.html")
        with open(frontend_html_path, "w", encoding="utf-8") as f:
            f.write(fe_content)
        print(f"Created frontend interface for {phase['title']} at {frontend_html_path}")

    # 2. Re-apply links to web/cesium/code.html directly using a helper function
    code_html_path = os.path.join(repo_root, "web", "cesium", "code.html")
    if os.path.exists(code_html_path):
        with open(code_html_path, "r", encoding="utf-8") as f:
            code_html = f.read()
            
        fixed_html = update_dashboard_html_links(code_html, is_web_path=True)
        
        with open(code_html_path, "w", encoding="utf-8") as f:
            f.write(fixed_html)
        print("Updated links in web/cesium/code.html")

        # 3. Synchronize to frontend of astrashield/phase_8_3d_visualization_cesiumjs_sync_navigation/code.html
        frontend_code_path = os.path.join(repo_root, "frontend of astrashield", "phase_8_3d_visualization_cesiumjs_sync_navigation", "code.html")
        os.makedirs(os.path.dirname(frontend_code_path), exist_ok=True)
        
        # Adjust paths to point to web directory since it is inside frontend of astrashield
        fe_html = fixed_html
        fe_html = fe_html.replace('href="../css/style.css"', 'href="../../web/css/style.css"')
        fe_html = fe_html.replace('href="../assets/', 'href="../../web/assets/')
        fe_html = fe_html.replace('src="../assets/', 'src="../../web/assets/')
        fe_html = fe_html.replace('\'../assets/', '\'../../web/assets/')
        fe_html = fe_html.replace('"../assets/', '"../../web/assets/')
        fe_html = fe_html.replace('src="../js/', 'src="../../web/js/')
        
        # Now update links for the frontend directory structure (relative links to other phases)
        fe_html = update_dashboard_html_links(fe_html, is_web_path=False)
        
        with open(frontend_code_path, "w", encoding="utf-8") as f:
            f.write(fe_html)
        print(f"Synchronized and updated frontend dashboard at {frontend_code_path}")

def update_dashboard_html_links(html_content, is_web_path=True):
    # Mapping of phases to directories
    phase_mapping = {
        "Phase 01: Foundation": "phase_1_foundation_configuration",
        "Phase 02: Ingestion": "phase_2_data_ingestion_curation",
        "Phase 03: Propagation": "phase_3_orbit_propagation",
        "Phase 04: Conjunction": "phase_4_conjunction_detection",
        "Phase 05: ML Risk": "phase_5_ml_collision_risk_prediction",
        "Phase 06: Planner": "phase_6_agentic_maneuver_planner",
        "Phase 07: Backend": "phase_7_backend_real_time_monitor",
        "Phase 08: Monitoring": "code.html",
        "Phase 09: SDR": "phase_9_sdr_ground_station_monitor",
        "Phase 10: Demo": "phase_10_integration_demo_dashboard"
    }
    
    # We want to replace the entire <a> tag for navigation so it navigates in-place (no target="_blank" and no onclick)
    for title, folder in phase_mapping.items():
        if title == "Phase 08: Monitoring":
            # Phase 8 is itself
            new_href = "code.html"
        else:
            if is_web_path:
                new_href = f"../assets/screens/{folder}/index.html"
            else:
                new_href = f"../{folder}/index.html"
                
        # Match an anchor tag ending with the specific Phase label
        # Example match: <a class="..." href="..." onclick="...">...Phase 01: Foundation</a>
        pattern = re.compile(
            r'(<a\s+[^>]*href\s*=\s*")([^"]*)("[^>]*>(?:(?!<\/a>)[\s\S])*?' + re.escape(title) + r'(?:(?!<\/a>)[\s\S])*?<\/a>)',
            re.IGNORECASE
        )
        
        def replace_anchor(match):
            a_start = match.group(1)
            old_href = match.group(2)
            a_rest = match.group(3)
            
            # Clean up target="_blank" or onclick from the rest of the tag
            a_rest_cleaned = re.sub(r'\s*target="_blank"', '', a_rest)
            a_rest_cleaned = re.sub(r'\s*onclick="[^"]*"', '', a_rest_cleaned)
            
            return a_start + new_href + a_rest_cleaned
            
        html_content = pattern.sub(replace_anchor, html_content)
        
    return html_content

if __name__ == "__main__":
    generate_screens()
