import os
import re
import shutil

PHASES = [
    {
        "dir": "phase_1_foundation_configuration",
        "title": "Phase 01: Pre-Launch (Foundation)",
        "design_dir": "stitch_architectural_design_system (1)"
    },
    {
        "dir": "phase_2_data_ingestion_curation",
        "title": "Phase 02: Ascent (Data Ingestion)",
        "design_dir": "stitch_architectural_design_system"
    },
    {
        "dir": "phase_3_orbit_propagation",
        "title": "Phase 03: Injection (Orbit Propagation)",
        "design_dir": "stitch_architectural_design_system (2)"
    },
    {
        "dir": "phase_4_conjunction_detection",
        "title": "Phase 04: Deployment (Conjunction Detection)",
        "design_dir": "stitch_architectural_design_system (3)"
    },
    {
        "dir": "phase_5_ml_collision_risk_prediction",
        "title": "Phase 05: Station-Keep (ML Collision Risk)",
        "design_dir": "stitch_architectural_design_system (4)"
    },
    {
        "dir": "phase_6_agentic_maneuver_planner",
        "title": "Phase 06: Conjunction (Agentic Planner)",
        "design_dir": "stitch_architectural_design_system (5)"
    },
    {
        "dir": "phase_7_backend_real_time_monitor",
        "title": "Phase 07: Avoidance (Backend Server)",
        "design_dir": "stitch_architectural_design_system (6)"
    },
    {
        "dir": "phase_8_collision_impact_view_simulation",
        "title": "Phase 08: Collision Impact Simulation",
        "design_dir": "stitch_architectural_design_system (7)"
    },
    {
        "dir": "phase_9_sdr_ground_station_monitor",
        "title": "Phase 09: Recovery (SDR Ground Station)",
        "design_dir": "stitch_architectural_design_system (8)"
    },
    {
        "dir": "phase_10_integration_demo_dashboard",
        "title": "Phase 10: EOL (Integration Demo)",
        "design_dir": "stitch_architectural_design_system (9)"
    }
]

def get_standardized_sidebar(active_phase_id, is_cesium_globe=False):
    if is_cesium_globe:
        prefix = "../assets/screens/"
        globe_link = "code.html"
        logs_link = "../assets/screens/phase_7_backend_real_time_monitor/index.html"
    else:
        prefix = "../"
        globe_link = "../../../cesium/code.html"
        logs_link = "../phase_7_backend_real_time_monitor/index.html"

    # Define all 11 phases in order
    links = [
        {
            "id": "phase_1",
            "name": "Pre-Launch",
            "icon": "rocket_launch",
            "href": f"{prefix}phase_1_foundation_configuration/index.html"
        },
        {
            "id": "phase_2",
            "name": "Ascent",
            "icon": "altitude",
            "href": f"{prefix}phase_2_data_ingestion_curation/index.html"
        },
        {
            "id": "phase_3",
            "name": "Injection",
            "icon": "hub",
            "href": f"{prefix}phase_3_orbit_propagation/index.html"
        },
        {
            "id": "phase_4",
            "name": "Deployment",
            "icon": "space_dashboard",
            "href": f"{prefix}phase_4_conjunction_detection/index.html"
        },
        {
            "id": "phase_5",
            "name": "Station-Keep",
            "icon": "radar",
            "href": f"{prefix}phase_5_ml_collision_risk_prediction/index.html"
        },
        {
            "id": "phase_6",
            "name": "Conjunction",
            "icon": "cognition",
            "href": f"{prefix}phase_6_agentic_maneuver_planner/index.html"
        },
        {
            "id": "phase_7",
            "name": "Avoidance",
            "icon": "warning",
            "href": f"{prefix}phase_7_backend_real_time_monitor/index.html"
        },
        {
            "id": "phase_8_globe",
            "name": "Monitoring",
            "icon": "query_stats",
            "href": globe_link
        },
        {
            "id": "phase_8b",
            "name": "Impact",
            "icon": "explosion",
            "href": f"{prefix}phase_8_collision_impact_view_simulation/index.html"
        },
        {
            "id": "phase_9",
            "name": "Recovery",
            "icon": "settings_backup_restore",
            "href": f"{prefix}phase_9_sdr_ground_station_monitor/index.html"
        },
        {
            "id": "phase_10",
            "name": "EOL",
            "icon": "delete_sweep",
            "href": f"{prefix}phase_10_integration_demo_dashboard/index.html"
        }
    ]

    nav_items_html = []
    for link in links:
        is_active = (link["id"] == active_phase_id)
        if is_active:
            item_html = (
                f'    <a class="flex items-center gap-3 px-3 py-2 bg-primary-container/20 text-cyber-lime border-l-4 border-cyber-lime scale-95 active:scale-90 duration-150 transition-all rounded font-status-label text-status-label uppercase tracking-widest truncate" href="{link["href"]}">\n'
                f'      <span class="material-symbols-outlined text-cyber-lime" style="font-size: 20px;">{link["icon"]}</span>\n'
                f'      <span>{link["name"]}</span>\n'
                f'    </a>'
            )
        else:
            item_html = (
                f'    <a class="flex items-center gap-3 px-3 py-2 text-on-surface-variant opacity-70 hover:bg-surface-container-highest/50 hover:text-primary transition-colors scale-95 active:scale-90 duration-150 group rounded font-status-label text-status-label uppercase tracking-widest truncate" href="{link["href"]}">\n'
                f'      <span class="material-symbols-outlined group-hover:text-primary transition-colors" style="font-size: 20px;">{link["icon"]}</span>\n'
                f'      <span>{link["name"]}</span>\n'
                f'    </a>'
            )
        nav_items_html.append(item_html)
    
    nav_html = "\n".join(nav_items_html)

    sidebar_html = f"""<aside class="hidden md:flex flex-col pt-20 pb-8 px-4 h-full bg-surface-container-low/80 backdrop-blur-lg border-r border-outline-variant/20 shadow-none fixed left-0 top-0 w-64 z-40 transition-transform duration-300">
  <!-- Header -->
  <div class="mb-8 px-2 flex items-center gap-3">
    <div class="w-10 h-10 rounded bg-surface-container-highest flex items-center justify-center border border-outline-variant/50 overflow-hidden shrink-0">
      <span class="material-symbols-outlined text-surface-tint fill" style="font-size: 24px;">account_circle</span>
    </div>
    <div class="flex flex-col">
      <span class="font-headline-md text-headline-md text-surface-tint leading-none mb-1 tracking-tight">MC-01 OPS</span>
      <span class="font-status-label text-status-label text-on-surface-variant uppercase tracking-widest opacity-80" style="font-size: 10px;">Orbital Analyst Alpha</span>
    </div>
  </div>
  <!-- Tabs -->
  <nav class="flex-1 flex flex-col gap-1 overflow-y-auto pr-2">
{nav_html}
  </nav>
  <!-- CTA -->
  <div class="mt-6 px-2">
    <button class="w-full flex items-center justify-center gap-2 py-3 px-4 bg-pulsar-red/10 border border-pulsar-red text-pulsar-red hover:bg-pulsar-red hover:text-white transition-colors rounded font-status-label text-status-label tracking-widest shadow-[0_0_15px_rgba(255,51,51,0.2)] hover:shadow-[0_0_20px_rgba(255,51,51,0.5)] btn-tactile">
      <span class="material-symbols-outlined" style="font-size: 18px;">power_settings_new</span>
      <span>EMERGENCY MANEUVER</span>
    </button>
  </div>
  <!-- Footer Tabs -->
  <div class="mt-8 pt-4 border-t border-outline-variant/20 flex flex-col gap-1 px-2">
    <a class="flex items-center gap-3 px-3 py-2 rounded text-on-surface-variant opacity-70 hover:bg-surface-container-highest/50 hover:text-primary transition-colors font-status-label text-status-label uppercase tracking-widest" href="{logs_link}">
      <span class="material-symbols-outlined" style="font-size: 20px;">terminal</span>
      <span>System Logs</span>
    </a>
    <a class="flex items-center gap-3 px-3 py-2 rounded text-on-surface-variant opacity-70 hover:bg-surface-container-highest/50 hover:text-primary transition-colors font-status-label text-status-label uppercase tracking-widest" href="#">
      <span class="material-symbols-outlined" style="font-size: 20px;">help</span>
      <span>Support</span>
    </a>
  </div>
</aside>"""

    return sidebar_html

def replace_sidebar(html_content, active_phase_id, is_cesium_globe=False):
    # Find the sidebar element starting with <aside or <nav that has class containing w-64
    pattern = re.compile(r'<(aside|nav)\s+[^>]*class\s*=\s*["\'][^"\']*w-64[^"\']*["\'][^>]*>', re.IGNORECASE)
    match = pattern.search(html_content)
    if not match:
        print(f"[warning] Could not find sidebar with w-64 class in HTML!")
        return html_content
    
    tag = match.group(1)
    start_pos = match.start()
    
    # Trace nested depth to find the matching closing tag
    depth = 1
    pos = match.end()
    
    open_pattern = re.compile(rf'<{tag}(?:\s|>|/)', re.IGNORECASE)
    close_pattern = re.compile(rf'</{tag}(?:\s|>)', re.IGNORECASE)
    
    while depth > 0 and pos < len(html_content):
        next_open = open_pattern.search(html_content, pos)
        next_close = close_pattern.search(html_content, pos)
        
        if not next_close:
            break
            
        if next_open and next_open.start() < next_close.start():
            depth += 1
            pos = next_open.end()
        else:
            depth -= 1
            pos = next_close.end()
            
    if depth == 0:
        end_pos = pos
        standardized_sidebar = get_standardized_sidebar(active_phase_id, is_cesium_globe)
        html_content = html_content[:start_pos] + standardized_sidebar + html_content[end_pos:]
    else:
        print(f"[warning] Did not find matching closing tag for sidebar <{tag}>!")
        
    return html_content

def inject_clock(html_content):
    if "utc-clock" in html_content or "phase-clock" in html_content or "sim-time" in html_content:
        return html_content

    pattern_btn = re.compile(r'(<button\s+[^>]*>(?:\s|<[^>]*>)*satellite_alt)', re.IGNORECASE)
    match_btn = pattern_btn.search(html_content)
    if not match_btn:
        return html_content

    clock_html = (
        '\n<div class="hidden md:flex items-center space-x-3 mr-4 font-telemetry-data text-telemetry-data text-on-surface-variant bg-surface-container-highest/20 px-3 py-1.5 rounded border border-outline-variant/10 shadow-[0_0_10px_rgba(0,0,0,0.1)]">\n'
        '  <span class="w-2 h-2 rounded-full bg-cyber-lime animate-pulse shadow-[0_0_8px_#ccff00]"></span>\n'
        '  <span class="text-[10px] uppercase opacity-60 tracking-widest">LIVE FEED</span>\n'
        '  <span class="text-[12px] text-primary" id="phase-clock"></span>\n'
        '</div>\n'
    )
    
    html_content = html_content.replace(match_btn.group(1), clock_html + match_btn.group(1), 1)

    clock_script = (
        '\n<script>\n'
        '  // Dynamic Live Clock\n'
        '  function updateClock() {\n'
        '    const el = document.getElementById("phase-clock");\n'
        '    if (el) el.textContent = new Date().toISOString().slice(0, 19) + "Z";\n'
        '  }\n'
        '  setInterval(updateClock, 1000);\n'
        '  updateClock();\n'
        '</script>\n'
    )
    
    html_content = html_content.replace('</body>', clock_script + '</body>')
    return html_content

def update_cesium_globe_sidebar(repo_root):
    cesium_code_path = os.path.join(repo_root, "web", "cesium", "code.html")
    if not os.path.exists(cesium_code_path):
        print(f"[generator] Error: {cesium_code_path} not found")
        return

    with open(cesium_code_path, "r", encoding="utf-8") as f:
        html = f.read()

    updated_html = replace_sidebar(html, "phase_8_globe", is_cesium_globe=True)
    
    with open(cesium_code_path, "w", encoding="utf-8") as f:
        f.write(updated_html)
    print("Successfully updated sidebar in web/cesium/code.html with standardized sidebar")

def generate_screens():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    stich_design_dir = os.path.join(repo_root, "stich design")
    web_screens_dir = os.path.join(repo_root, "web", "assets", "screens")
    
    if not os.path.exists(stich_design_dir):
        print(f"[generator] Error: {stich_design_dir} does not exist!")
        return

    dir_to_phase_id = {
        "phase_1_foundation_configuration": "phase_1",
        "phase_2_data_ingestion_curation": "phase_2",
        "phase_3_orbit_propagation": "phase_3",
        "phase_4_conjunction_detection": "phase_4",
        "phase_5_ml_collision_risk_prediction": "phase_5",
        "phase_6_agentic_maneuver_planner": "phase_6",
        "phase_7_backend_real_time_monitor": "phase_7",
        "phase_8_collision_impact_view_simulation": "phase_8b",
        "phase_9_sdr_ground_station_monitor": "phase_9",
        "phase_10_integration_demo_dashboard": "phase_10"
    }

    for phase in PHASES:
        design_folder = phase["design_dir"]
        design_html_path = os.path.join(stich_design_dir, design_folder, "code.html")
        
        if not os.path.exists(design_html_path):
            print(f"[generator] Error: Custom design file not found: {design_html_path}")
            continue
            
        print(f"Processing high-fidelity template: {design_folder} for {phase['dir']}")
        
        with open(design_html_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        phase_id = dir_to_phase_id.get(phase["dir"])
        content = replace_sidebar(content, phase_id, is_cesium_globe=False)
        
        content = inject_clock(content)

        # 1. Replace Tailwind CDN with local path
        content = content.replace(
            "https://cdn.tailwindcss.com?plugins=forms,container-queries",
            "../../../assets/tailwind.min.js"
        )
        
        # 2. Add SpaceX CSS files right before </head>
        spacex_head = (
            '  <link rel="stylesheet" href="../../../css/spacex.css">\n'
            '  <link rel="stylesheet" href="../../../css/spacex-screens.css">\n'
            '</head>'
        )
        content = content.replace('</head>', spacex_head, 1)
        
        # 3. Add sx-screen class to body
        content = content.replace('<body class="', '<body class="sx-screen ', 1)
        
        # 4. Insert SpaceX top nav and phase header at body start
        phase_title_clean = phase["title"]
        phase_num = "PHASE 01"
        phase_name = "FOUNDATION CONFIGURATION"
        if ":" in phase_title_clean:
            phase_num = phase_title_clean.split(":")[0].strip()
            rest = phase_title_clean.split(":")[1]
            if "(" in rest:
                phase_name = rest.split("(")[0].strip()
            else:
                phase_name = rest.strip()
        
        spacex_header = f"""  <nav class="sx-nav">
    <div class="sx-nav__brand">ASTRASHIELD</div>
    <div class="sx-nav__links">
      <a href="../../../index.html">MISSION CONTROL</a>
      <a href="../../../landing/index.html">OVERVIEW</a>
    </div>
    <div class="sx-nav__menu">MENU</div>
  </nav>
  <header class="sx-screen__head">
    <span class="sx-eyebrow">{phase_num.upper()}</span>
    <h1 class="sx-h2">{phase_name.upper()}</h1>
  </header>
  <main class="sx-screen__body">"""
        
        body_match = re.search(r'<body[^>]*>', content)
        if body_match:
            insert_pos = body_match.end()
            content = content[:insert_pos] + "\n" + spacex_header + content[insert_pos:]
            
        # 5. Add closing tag for main and the footer before </body>
        spacex_footer = """  </main>
  <footer class="sx-footer">
    <span>(C) 2026 ASTRASHIELD</span>
    <div class="sx-footer__links">
      <a href="../../../index.html">MISSION CONTROL</a>
    </div>
  </footer>\n"""
        content = content.replace('</body>', spacex_footer + '</body>', 1)
        
        web_phase_dir = os.path.join(web_screens_dir, phase["dir"])
        os.makedirs(web_phase_dir, exist_ok=True)
        
        src_png = os.path.join(stich_design_dir, design_folder, "screen.png")
        dst_png = os.path.join(web_phase_dir, "screen.png")
        if os.path.exists(src_png):
            try:
                shutil.copy(src_png, dst_png)
                print(f"  Copied screen.png successfully")
            except Exception as e:
                print(f"  Failed to copy screen.png: {e}")
                
        web_html_path = os.path.join(web_phase_dir, "index.html")
        with open(web_html_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  Saved generated dashboard to {web_html_path}")

    update_cesium_globe_sidebar(repo_root)

if __name__ == "__main__":
    generate_screens()
