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

def update_sidebar_links(html_content, current_phase_dir):
    # Relative path links from the web/assets/screens/phase_*/ directories
    link_ph1 = "../phase_1_foundation_configuration/index.html"
    link_ph2 = "../phase_2_data_ingestion_curation/index.html"
    link_ph3 = "../phase_3_orbit_propagation/index.html"
    link_ph4 = "../phase_4_conjunction_detection/index.html"
    link_ph5 = "../phase_5_ml_collision_risk_prediction/index.html"
    link_ph6 = "../phase_6_agentic_maneuver_planner/index.html"
    link_ph7 = "../phase_7_backend_real_time_monitor/index.html"
    link_ph8 = "../../../cesium/code.html"
    link_ph8b = "../phase_8_collision_impact_view_simulation/index.html"
    link_ph9 = "../phase_9_sdr_ground_station_monitor/index.html"
    link_ph10 = "../phase_10_integration_demo_dashboard/index.html"

    # Match all <a> tags that have href="#" or similar
    pattern = re.compile(r'<a\s+([^>]*href\s*=\s*[\'"]#[\'"][^>]*)>([\s\S]*?)</a>', re.IGNORECASE)

    def replace_link(match):
        attrs = match.group(1)
        inner = match.group(2)
        inner_lower = inner.lower()
        
        if "phase 10" in inner_lower or "eol" in inner_lower or "demo" in inner_lower:
            new_href = link_ph10
        elif "phase 01" in inner_lower or "phase 1" in inner_lower or "pre-launch" in inner_lower or "foundation" in inner_lower:
            new_href = link_ph1
        elif "phase 02" in inner_lower or "phase 2" in inner_lower or "ascent" in inner_lower or "ingestion" in inner_lower:
            new_href = link_ph2
        elif "phase 03" in inner_lower or "phase 3" in inner_lower or "injection" in inner_lower or "propagation" in inner_lower:
            new_href = link_ph3
        elif "phase 04" in inner_lower or "phase 4" in inner_lower or "deployment" in inner_lower or "conjunction" in inner_lower:
            new_href = link_ph4
        elif "phase 05" in inner_lower or "phase 5" in inner_lower or "station-keep" in inner_lower or "ml risk" in inner_lower or "ml collision" in inner_lower:
            new_href = link_ph5
        elif "phase 06" in inner_lower or "phase 6" in inner_lower or "planner" in inner_lower:
            new_href = link_ph6
        elif "phase 07" in inner_lower or "phase 7" in inner_lower or "backend" in inner_lower or "avoidance" in inner_lower:
            new_href = link_ph7
        elif "phase 08" in inner_lower or "phase 8" in inner_lower or "monitoring" in inner_lower or "globe" in inner_lower:
            if "08b" in inner_lower or "impact" in inner_lower:
                new_href = link_ph8b
            else:
                new_href = link_ph8
        elif "phase 09" in inner_lower or "phase 9" in inner_lower or "recovery" in inner_lower or "sdr" in inner_lower:
            new_href = link_ph9
        elif "system logs" in inner_lower or "syslog" in inner_lower:
            new_href = link_ph7
        else:
            return match.group(0)
            
        attrs_updated = re.sub(r'href\s*=\s*[\'"]#[\'"]', f'href="{new_href}"', attrs, flags=re.IGNORECASE)
        attrs_updated = re.sub(r'\s*target\s*=\s*[\'"]_blank[\'"]', '', attrs_updated, flags=re.IGNORECASE)
        attrs_updated = re.sub(r'\s*onclick\s*=\s*[\'"][^\'"]*[\'"]', '', attrs_updated, flags=re.IGNORECASE)
        
        return f'<a {attrs_updated}>{inner}</a>'
        
    html_content = pattern.sub(replace_link, html_content)
    
    # Inject Phase 08b link immediately after Phase 08 link
    escaped_link_ph8 = re.escape(link_ph8)
    pattern_ph8 = re.compile(
        r'(<a\s+[^>]*href\s*=\s*[\'"]' + escaped_link_ph8 + r'[\'"][^>]*>)([\s\S]*?Phase\s*0?8(?:(?!<\/a>)[\s\S])*?)(<\/a>)',
        re.IGNORECASE
    )
    
    match_ph8 = pattern_ph8.search(html_content)
    if match_ph8:
        full_anchor = match_ph8.group(0)
        tag_start = match_ph8.group(1)
        inner_content = match_ph8.group(2)
        tag_end = match_ph8.group(3)
        
        is_ph8b_page = (current_phase_dir == "phase_8_collision_impact_view_simulation")
        
        # Determine styling classes based on existing navigation bar classes
        active_classes = "flex items-center gap-3 px-3 py-2.5 rounded bg-primary-container/20 text-cyber-lime border-l-4 border-cyber-lime scale-95 active:scale-90 duration-150"
        inactive_classes = "flex items-center gap-3 px-3 py-2.5 text-on-surface-variant opacity-60 hover:bg-surface-container-highest/60 hover:text-primary transition-all duration-200 rounded-DEFAULT"
        
        if "px-3 py-2 rounded" in html_content:
            active_classes = "flex items-center gap-3 px-3 py-2 rounded bg-primary-container/20 text-cyber-lime border-l-4 border-cyber-lime scale-95 active:scale-90 duration-150"
            inactive_classes = "flex items-center gap-3 px-3 py-2 rounded text-on-surface-variant opacity-70 hover:bg-surface-container-highest/50 hover:text-primary transition-colors scale-95 active:scale-90 duration-150"
        elif "px-4 py-3 rounded-r-DEFAULT" in html_content:
            active_classes = "bg-gradient-to-r from-cyber-lime/10 to-transparent text-cyber-lime border-l-2 border-cyber-lime shadow-[inset_0_0_10px_rgba(204,255,0,0.05)] transition-colors duration-150 flex items-center gap-3 px-4 py-3 rounded-r-DEFAULT font-telemetry-data text-status-label uppercase tracking-widest"
            inactive_classes = "text-on-surface-variant opacity-60 hover:opacity-100 hover:bg-surface-container-highest/30 transition-all duration-150 flex items-center gap-3 px-4 py-3 rounded-r-DEFAULT border-l-2 border-transparent font-telemetry-data text-status-label uppercase tracking-widest"
        
        if is_ph8b_page:
            # Swap active style: Globe gets inactive, Impact gets active
            new_tag_start = re.sub(r'class\s*=\s*[\'"][^\'"]*[\'"]', f'class="{inactive_classes}"', tag_start)
            new_inner = inner_content.replace("Phase 08: Monitoring", "Phase 08: Globe")
            phase8_globe_link = f"{new_tag_start}{new_inner}{tag_end}"
            
            ph8b_tag_start = re.sub(r'class\s*=\s*[\'"][^\'"]*[\'"]', f'class="{active_classes}"', tag_start)
            ph8b_tag_start = re.sub(r'href\s*=\s*[\'"][^\'"]*[\'"]', f'href="{link_ph8b}"', ph8b_tag_start)
            ph8b_inner = inner_content.replace("query_stats", "explosion")
            ph8b_inner = ph8b_inner.replace("Phase 08: Monitoring", "Phase 08b: Impact")
            phase8b_impact_link = f"{ph8b_tag_start}{ph8b_inner}{tag_end}"
        else:
            # Both are inactive
            new_inner = inner_content.replace("Phase 08: Monitoring", "Phase 08: Globe")
            phase8_globe_link = f"{tag_start}{new_inner}{tag_end}"
            
            ph8b_tag_start = re.sub(r'href\s*=\s*[\'"][^\'"]*[\'"]', f'href="{link_ph8b}"', tag_start)
            ph8b_inner = inner_content.replace("query_stats", "explosion")
            ph8b_inner = ph8b_inner.replace("Phase 08: Monitoring", "Phase 08b: Impact")
            phase8b_impact_link = f"{ph8b_tag_start}{ph8b_inner}{tag_end}"
            
        replacement = f"{phase8_globe_link}\n{phase8b_impact_link}"
        html_content = html_content.replace(full_anchor, replacement)
    
    return html_content

def inject_clock(html_content):
    # If a clock element is already present, skip
    if "utc-clock" in html_content or "phase-clock" in html_content or "sim-time" in html_content:
        return html_content

    # Inject the clock HTML container before the first header button (with satellite_alt)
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

    # Inject update clock script right before </body>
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

    # Check if Phase 08b is already in the sidebar to prevent duplicate injection
    if "phase_8_collision_impact_view_simulation" in html:
        print("[generator] Phase 08b link already exists in web/cesium/code.html sidebar")
        return

    # In web/cesium/code.html, the active tab for Phase 08 Globe looks like:
    # <!-- ACTIVE TAB (Phase 08 monitoring is this page) -->
    # <a class="... text-cyber-lime ..." href="code.html">...Phase 08: Monitoring (Globe)...</a>
    target_pattern = re.compile(
        r'(<!-- ACTIVE TAB[^>]*-->\s*<a\s+[^>]*href\s*=\s*["\']code\.html["\'][^>]*>(?:(?!<\/a>)[\s\S])*?Phase\s*0?8(?:(?!<\/a>)[\s\S])*?<\/a>)',
        re.IGNORECASE
    )
    
    match = target_pattern.search(html)
    if not match:
        # Fallback if no comment
        target_pattern = re.compile(
            r'(<a\s+[^>]*href\s*=\s*["\']code\.html["\'][^>]*>(?:(?!<\/a>)[\s\S])*?Phase\s*0?8(?:(?!<\/a>)[\s\S])*?<\/a>)',
            re.IGNORECASE
        )
        match = target_pattern.search(html)

    if match:
        full_anchor = match.group(1)
        # We append Phase 08b Impact immediately after Globe as an inactive tab
        ph8b_link = (
            '\n<a class="flex items-center gap-3 px-3 py-2 rounded text-on-surface-variant opacity-70 hover:bg-surface-container-highest/50 hover:text-primary transition-colors scale-95 active:scale-90 duration-150" href="../assets/screens/phase_8_collision_impact_view_simulation/index.html">\n'
            '<span class="material-symbols-outlined text-[20px]" data-icon="explosion">explosion</span>\n'
            '<span class="font-status-label text-status-label uppercase tracking-widest">Phase 08b: Impact</span>\n'
            '</a>'
        )
        
        updated_html = html.replace(full_anchor, f"{full_anchor}{ph8b_link}")
        with open(cesium_code_path, "w", encoding="utf-8") as f:
            f.write(updated_html)
        print("Successfully updated sidebar in web/cesium/code.html with Phase 08b link")
    else:
        print("[generator] Warning: Could not find Phase 08 link to inject Phase 08b in web/cesium/code.html")

def generate_screens():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    stich_design_dir = os.path.join(repo_root, "stich design")
    web_screens_dir = os.path.join(repo_root, "web", "assets", "screens")
    
    # Verify stich design directory exists
    if not os.path.exists(stich_design_dir):
        print(f"[generator] Error: {stich_design_dir} does not exist!")
        return

    # Loop through all phases
    for phase in PHASES:
        design_folder = phase["design_dir"]
        design_html_path = os.path.join(stich_design_dir, design_folder, "code.html")
        
        if not os.path.exists(design_html_path):
            print(f"[generator] Error: Custom design file not found: {design_html_path}")
            continue
            
        print(f"Processing high-fidelity template: {design_folder} for {phase['dir']}")
        
        # Read the design html
        with open(design_html_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # 1. Update all sidebar links to run in-place
        content = update_sidebar_links(content, phase["dir"])
        
        # 2. Inject live clock container and update script
        content = inject_clock(content)
        
        # 3. Create destination directory
        web_phase_dir = os.path.join(web_screens_dir, phase["dir"])
        os.makedirs(web_phase_dir, exist_ok=True)
        
        # 4. Copy screen.png preview image if present
        src_png = os.path.join(stich_design_dir, design_folder, "screen.png")
        dst_png = os.path.join(web_phase_dir, "screen.png")
        if os.path.exists(src_png):
            try:
                shutil.copy(src_png, dst_png)
                print(f"  Copied screen.png successfully")
            except Exception as e:
                print(f"  Failed to copy screen.png: {e}")
                
        # 5. Save the generated HTML
        web_html_path = os.path.join(web_phase_dir, "index.html")
        with open(web_html_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  Saved generated dashboard to {web_html_path}")

    # Update web/cesium/code.html sidebar links
    update_cesium_globe_sidebar(repo_root)

if __name__ == "__main__":
    generate_screens()
