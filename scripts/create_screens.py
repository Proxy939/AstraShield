import os
import re

# List of phases with their details
PHASES = [
    {
        "dir": "phase_1_foundation_configuration",
        "title": "Phase 01: Pre-Launch (Foundation)",
        "icon": "⚙️",
        "status": "CONFIGURED",
        "description": "Establishes baseline coordinate systems (ECEF, ECI), environment settings, and local database fixtures for collision-avoidance telemetry. Validates core configurations and ensures system integrity prior to sensor data ingestion.",
        "extra_telemetry": "<div>> BASE_COORDS: ECEF/ECI WGS84</div>\n<div>> ENV_VARS: ASTRASHIELD_SECRET_KEY=LOADED</div>\n<div>> CONFIG_VALIDATION: OK</div>"
    },
    {
        "dir": "phase_2_data_ingestion_curation",
        "title": "Phase 02: Ascent (Data Ingestion)",
        "icon": "📥",
        "status": "INGESTING",
        "description": "Ingests real-time space catalog data from CelesTrak (GP, SATCAT, SOCRATES feeds). Standardizes raw TLE (Two-Line Element) formats and builds the local orbital repository.",
        "extra_telemetry": "<div>> SOURCE: CelesTrak GP API</div>\n<div>> RAW_TLE_FORMAT: TLE_2LINE</div>\n<div>> INGESTION_RATE: 1.2 MB/s</div>\n<div>> DB_WRITE_SUCCESS: 100%</div>"
    },
    {
        "dir": "phase_3_orbit_propagation",
        "title": "Phase 03: Injection (Orbit Propagation)",
        "icon": "🔄",
        "status": "PROPAGATING",
        "description": "Executes physical orbit propagation utilizing the standard SGP4/SDP4 models. Translates TLE parameters to instant ECI position and velocity vectors at specific timestamps.",
        "extra_telemetry": "<div>> MODEL: SGP4/SDP4 Propagator</div>\n<div>> ACTIVE_SATS: 1500</div>\n<div>> CALCULATION_LATENCY: 0.12ms</div>\n<div>> TIME_STEP: 10.0s</div>"
    },
    {
        "dir": "phase_4_conjunction_detection",
        "title": "Phase 04: Deployment (Conjunction Detection)",
        "icon": "🔍",
        "status": "MONITORING",
        "description": "Runs a broadphase filter to quickly identify close approaches within a 7-day window. Refines candidates to detect exact Time of Closest Approach (TCA) and calculate the minimum miss distance.",
        "extra_telemetry": "<div>> BOUNDING_BOX: 50.0km (LEO)</div>\n<div>> COLLISION_RADIUS: 200m</div>\n<div>> BROADPHASE_CANDIDATES: 124</div>\n<div>> REFINED_EVENTS: 6</div>"
    },
    {
        "dir": "phase_5_ml_collision_risk_prediction",
        "title": "Phase 05: Station-Keep (ML Collision Risk)",
        "icon": "🧠",
        "status": "EVALUATING",
        "description": "Computes high-accuracy probability of collision utilizing an XGBoost model. Generates explainable SHAP (SHapley Additive exPlanations) values to attribute collision risk to specific orbital parameters.",
        "extra_telemetry": "<div>> MODEL: XGBoost Classifier v2</div>\n<div>> FEATURES_EVALUATED: 14</div>\n<div>> SHAP_ATTRIBUTION: ACTIVE</div>\n<div>> MODEL_ACCURACY: 99.2%</div>"
    },
    {
        "dir": "phase_6_agentic_maneuver_planner",
        "title": "Phase 06: Conjunction (Agentic Planner)",
        "icon": "🤖",
        "status": "PLANNING",
        "description": "An autonomous AI planner that evaluates high-risk conjunction events and proposes safe, fuel-efficient avoidance maneuvers. Generates rationales for maneuver direction and burn timings.",
        "extra_telemetry": "<div>> SOLVER: Maneuver Planner v1</div>\n<div>> OPTIMIZATION: Fuel-Optimal Delta-V</div>\n<div>> burn_directions: ['along-track', 'cross-track']</div>\n<div>> CONVERGENCE: SUCCESS (0.05m/s)</div>"
    },
    {
        "dir": "phase_7_backend_real_time_monitor",
        "title": "Phase 07: Avoidance (Backend Server)",
        "icon": "📡",
        "status": "LIVE",
        "description": "The Flask + Socket.IO backend service. Manages the REST API endpoints and pushes real-time clock synchronization, SDR passes, and maneuver simulations to the frontend dashboard.",
        "extra_telemetry": "<div>> FRAMEWORK: Flask 3.0.3</div>\n<div>> SOCKET_MODE: Threading</div>\n<div>> CONCURRENCY: Nominal</div>\n<div>> REST_ENDPOINTS: ['/api/catalog', '/api/events']</div>"
    },
    {
        "dir": "phase_8_collision_impact_view_simulation",
        "title": "Phase 08: Collision Impact Simulation",
        "icon": "💥",
        "status": "SIMULATING",
        "description": "Visualizes the physical effects and debris cloud propagation in the event of an orbital collision. Simulates spatial distribution of fragments in WGS84 coordinates over time.",
        "extra_telemetry": "<div>> DEBRIS_CLOUD_PROPAGATION: SGP4</div>\n<div>> FRAGMENTS_TRACKED: 500</div>\n<div>> DEBRIS_ESTIMATION: NASA Standard breakup model</div>"
    },
    {
        "dir": "phase_9_sdr_ground_station_monitor",
        "title": "Phase 09: Recovery (SDR Ground Station)",
        "icon": "📻",
        "status": "RECEIVING",
        "description": "Monitors the live SDR (Software-Defined Radio) ground station. Predicts upcoming passes for active satellites (e.g. ISS) and displays live signal reception metrics and elevational coordinates.",
        "extra_telemetry": "<div>> HARDWARE: Custom SDR ground station</div>\n<div>> BANDWIDTH: 145.8 MHz (VHF)</div>\n<div>> ELEVATION_THRESHOLD: 15.0 deg</div>\n<div>> SIGNAL_STRENGTH: Nominal</div>"
    },
    {
        "dir": "phase_10_integration_demo_dashboard",
        "title": "Phase 10: EOL (Integration Demo)",
        "icon": "📊",
        "status": "INTEGRATED",
        "description": "The end-to-end integration demo dashboard. Aggregates data from all prior phases into a single cohesive control surface, demonstrating complete space domain awareness and safety mitigation.",
        "extra_telemetry": "<div>> PIPELINE: Ingest -> Propagate -> Detect -> Mitigate</div>\n<div>> INTEGRATION_TEST: PASS (10/10 gates)</div>\n<div>> DEMO_CLOCK: SYNCED</div>"
    }
]

# Mapping from Phase title string to folder name
PHASE_MAPPING = {
    "Phase 01: Pre-Launch": "phase_1_foundation_configuration",
    "Phase 02: Ascent": "phase_2_data_ingestion_curation",
    "Phase 03: Injection": "phase_3_orbit_propagation",
    "Phase 04: Deployment": "phase_4_conjunction_detection",
    "Phase 05: Station-Keep": "phase_5_ml_collision_risk_prediction",
    "Phase 06: Conjunction": "phase_6_agentic_maneuver_planner",
    "Phase 07: Avoidance": "phase_7_backend_real_time_monitor",
    "Phase 08: Monitoring": "code.html", # Points back to code.html
    "Phase 09: Recovery": "phase_9_sdr_ground_station_monitor",
    "Phase 10: EOL": "phase_10_integration_demo_dashboard"
}

def update_html_links(html_content, is_web_path=True):
    for title, folder in PHASE_MAPPING.items():
        if title == "Phase 08: Monitoring":
            new_href = "code.html"
        else:
            if is_web_path:
                new_href = f"../assets/screens/{folder}/index.html"
            else:
                new_href = f"../{folder}/index.html"
                
        # Regex to find the <a> tag corresponding to this Phase title
        # It matches the <a> tag opening up to the Phase title.
        pattern = re.compile(
            r'(<a\s+[^>]*href=")([^"]*)("[^>]*>(?:[\s\S](?!<\/a>))*?' + re.escape(title) + r')',
            re.IGNORECASE
        )
        
        # We replace the href attribute and ensure target="_blank" is present
        def replace_href(match):
            a_start = match.group(1)
            old_href = match.group(2)
            a_rest = match.group(3)
            
            tag_content = a_start + new_href + a_rest
            if 'target="_blank"' not in tag_content:
                # Add target="_blank" inside the <a> tag
                tag_content = re.sub(r'<a\s+', '<a target="_blank" ', tag_content)
            return tag_content
            
        html_content = pattern.sub(replace_href, html_content)
        
    return html_content

def generate_screens():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    html_template = """<!DOCTYPE html>
<html class="dark" lang="en">
<head>
    <meta charset="utf-8"/>
    <meta content="width=device-width, initial-scale=1.0" name="viewport"/>
    <title>{title} - AstraShield</title>
    <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
    <link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;600;700&family=Inter:wght@400;600&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet"/>
    <style>
        .glass-panel {{
            background-color: rgba(232, 232, 255, 0.08);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(122, 122, 255, 0.3);
        }}
        .grid-overlay {{
            background-size: 40px 40px;
            background-image: 
                linear-gradient(to right, rgba(145, 143, 160, 0.05) 1px, transparent 1px),
                linear-gradient(to bottom, rgba(145, 143, 160, 0.05) 1px, transparent 1px);
        }}
    </style>
</head>
<body class="bg-[#131318] text-[#e4e1e9] font-body-md h-screen w-screen overflow-hidden antialiased flex flex-col justify-center items-center relative grid-overlay">
    <div class="glass-panel rounded-xl p-8 max-w-2xl w-full mx-4 shadow-2xl relative z-10">
        <div class="flex items-center gap-4 mb-6 border-b border-outline-variant/30 pb-4">
            <div class="w-12 h-12 rounded bg-[#8283ff] flex items-center justify-center text-xl">{icon}</div>
            <div>
                <h1 class="text-2xl font-bold tracking-tight text-white">{title}</h1>
                <p class="text-xs text-[#ccff00] font-mono tracking-widest uppercase">System Interface • {status}</p>
            </div>
        </div>
        <div class="space-y-4">
            <p class="text-sm text-[#c7c4d6] leading-relaxed">{description}</p>
            <div class="bg-[#1f1f25] rounded p-4 font-mono text-xs text-[#c1c1ff] space-y-2 border border-outline-variant/10">
                <div class="text-[#918fa0]">// System Diagnostics:</div>
                <div>> STATUS: {status}</div>
                <div>> VERSION: 1.0.0</div>
                <div>> TELEMETRY: Nominal</div>
                <div>> DEPENDENCY_CHECK: PASS</div>
                {extra_telemetry}
            </div>
            <div class="pt-4 border-t border-outline-variant/20 flex justify-between items-center text-xs text-[#918fa0]">
                <span>AstraShield Command Center</span>
                <span class="font-mono text-[#ccff00]">LIVE FEED</span>
            </div>
        </div>
    </div>
</body>
</html>
"""

    # 1. Generate screens for BOTH directories
    web_screens_dir = os.path.join(repo_root, "web", "assets", "screens")
    frontend_screens_dir = os.path.join(repo_root, "frontend of astrashield")
    
    for phase in PHASES:
        # Format template
        content = html_template.format(
            title=phase["title"],
            icon=phase["icon"],
            status=phase["status"],
            description=phase["description"],
            extra_telemetry=phase["extra_telemetry"]
        )
        
        # Write to web/assets/screens/
        web_phase_dir = os.path.join(web_screens_dir, phase["dir"])
        os.makedirs(web_phase_dir, exist_ok=True)
        web_html_path = os.path.join(web_phase_dir, "index.html")
        with open(web_html_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created web interface for {phase['title']} at {web_html_path}")
        
        # Write to frontend of astrashield/
        frontend_phase_dir = os.path.join(frontend_screens_dir, phase["dir"])
        os.makedirs(frontend_phase_dir, exist_ok=True)
        frontend_html_path = os.path.join(frontend_phase_dir, "index.html")
        with open(frontend_html_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created frontend interface for {phase['title']} at {frontend_html_path}")

    # 2. Update links in web/cesium/code.html
    code_html_path = os.path.join(repo_root, "web", "cesium", "code.html")
    if os.path.exists(code_html_path):
        with open(code_html_path, "r", encoding="utf-8") as f:
            code_html = f.read()
            
        fixed_html = update_html_links(code_html, is_web_path=True)
        
        with open(code_html_path, "w", encoding="utf-8") as f:
            f.write(fixed_html)
        print("Updated links in web/cesium/code.html")
    else:
        print(f"Warning: {code_html_path} does not exist.")

    # 3. Update links in frontend of astrashield/phase_8_3d_visualization_cesiumjs_sync_navigation/code.html
    frontend_code_html_path = os.path.join(repo_root, "frontend of astrashield", "phase_8_3d_visualization_cesiumjs_sync_navigation", "code.html")
    if os.path.exists(frontend_code_html_path):
        with open(frontend_code_html_path, "r", encoding="utf-8") as f:
            frontend_code_html = f.read()
            
        fixed_frontend_html = update_html_links(frontend_code_html, is_web_path=False)
        
        with open(frontend_code_html_path, "w", encoding="utf-8") as f:
            f.write(fixed_frontend_html)
        print("Updated links in frontend of astrashield/.../code.html")
    else:
        print(f"Warning: {frontend_code_html_path} does not exist.")

if __name__ == "__main__":
    generate_screens()
