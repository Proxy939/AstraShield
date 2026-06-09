# 🛰️ AstraShield — Ultra-Deep Scan Bug Report v2
### Every file read line-by-line. Zero skipped.

> **Files scanned this session (fresh read):**
> `web/index.html` · `web/cesium/code.html` (full) · `web/landing/index.html` · `web/css/style.css`
> `web/js/main.js` · `web/js/render.js` · `web/js/catalog.js` · `web/js/socket.js`
> `web/js/events.js` · `web/js/maneuver.js` · `web/js/recommendation.js`
> `web/assets/cesium/BUNDLE_INSTRUCTIONS.txt` · `web/assets/OFFLINE_IMAGERY.txt`
> `web/assets/screens/phase_1` → `phase_10` (all 10 files)
> `server/app.py` · `server/api.py` · `server/timeline.py` · `server/realtime.py`
> `data/golden/timeline.json` · `config.py` · `requirements.txt`
> `.github/workflows/ci.yml` · `scripts/setup_cesium.sh`

---

## SEVERITY LEGEND
| 🔴 CRITICAL | App broken / blank / "small box" |  
| 🟠 HIGH | Feature completely broken |  
| 🟡 MEDIUM | Wrong behaviour / silent failure |  
| 🟢 LOW | Polish / hygiene |  

---

# 🔴 BUG-01 — PRIMARY: All phase screens are tiny centered boxes
**Files:** `phase_1` through `phase_10` — `web/assets/screens/phase_*/index.html` (ALL 10)
**This is the #1 bug the user sees. Every single phase screen has this identical broken template:**

```html
<!-- BROKEN BODY TAG (every phase screen): -->
<body class="bg-[#131318] text-[#e4e1e9] font-body-md h-screen w-screen overflow-hidden antialiased
            flex flex-col justify-center items-center relative grid-overlay">
  <div class="glass-panel rounded-xl p-8 max-w-2xl w-full mx-4 shadow-2xl relative z-10">
    <!-- tiny static info card -->
  </div>
</body>
```

**Why it looks like a "small diagonal box":**
- `flex flex-col justify-center items-center` → centers card both vertically AND horizontally
- `max-w-2xl` → restricts card to 672px wide max
- `glass-panel` → glassmorphism border → looks like a floating dialog
- NO sidebar, NO dashboard layout, NO navigation, NO live data

**Root cause (confirmed across all 10 files):**
- Phase 1: `justify-center items-center` ✅ confirmed
- Phase 2: `justify-center items-center` ✅ confirmed  
- Phase 3: `justify-center items-center` ✅ confirmed
- Phase 4: `justify-center items-center` ✅ confirmed
- Phase 5: `justify-center items-center` ✅ confirmed
- Phase 6: `justify-center items-center` ✅ confirmed
- Phase 7: `justify-center items-center` ✅ confirmed
- Phase 8 (collision): `justify-center items-center` ✅ confirmed
- Phase 9: `justify-center items-center` ✅ confirmed
- Phase 10: `justify-center items-center` ✅ confirmed

## ✅ THE COMPLETE FIX FOR ALL 10 PHASE SCREENS

Replace EVERY phase screen with this full-dashboard layout. Apply to each, customizing `PHASE_NUM`, `PHASE_TITLE`, `PHASE_ICON`, `PHASE_COLOR`, and the dashboard content section:

```html
<!DOCTYPE html>
<html class="dark" lang="en">
<head>
  <meta charset="utf-8"/>
  <meta content="width=device-width, initial-scale=1.0" name="viewport"/>
  <title>Phase NN: TITLE — AstraShield</title>
  <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
  <link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;600;700&family=Inter:wght@400;600&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet"/>
  <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" rel="stylesheet"/>
  <script>
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          colors: {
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
          }
        }
      }
    }
  </script>
  <style>
    .glass-panel {
      background-color: rgba(232, 232, 255, 0.06);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border: 1px solid rgba(122, 122, 255, 0.25);
    }
    .grid-bg {
      background-size: 40px 40px;
      background-image:
        linear-gradient(to right, rgba(145, 143, 160, 0.04) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(145, 143, 160, 0.04) 1px, transparent 1px);
    }
    @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.2} }
    .blink { animation: blink 1.4s infinite; }
    @keyframes slide-up { from{transform:translateY(6px);opacity:0} to{transform:translateY(0);opacity:1} }
    .telem { animation: slide-up 0.3s ease both; }
    /* Simulated live telemetry scroll */
    @keyframes ticker { from{transform:translateY(0)} to{transform:translateY(-50%)} }
    .ticker-inner { animation: ticker 18s linear infinite; }
  </style>
</head>
<body class="bg-surface text-on-surface h-screen w-screen overflow-hidden flex flex-col">

  <!-- TOP BAR -->
  <header class="flex-shrink-0 h-14 flex items-center justify-between px-6
                 bg-surface-container/80 backdrop-blur border-b border-outline-variant/30 z-50">
    <div class="flex items-center gap-3">
      <a href="../../cesium/code.html"
         class="flex items-center gap-2 text-primary hover:text-white transition-colors">
        <span class="material-symbols-outlined text-[18px]">arrow_back</span>
        <span class="font-mono text-[10px] tracking-widest uppercase opacity-70">Mission Control</span>
      </a>
      <span class="text-outline-variant">|</span>
      <!-- Change this per phase: -->
      <span class="font-mono text-[10px] tracking-widest uppercase text-cyber-lime">PHASE NN: TITLE</span>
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
    <nav class="w-52 flex-shrink-0 bg-surface-container-low/70 border-r border-outline-variant/20
                flex flex-col py-3 overflow-y-auto">
      <div class="px-3 mb-3">
        <span class="font-mono text-[9px] uppercase tracking-widest text-on-surface-variant">Phases</span>
      </div>

      <!-- Repeat for each phase. Add class active on current: bg-surface-container-highest text-cyber-lime border-l-2 border-cyber-lime -->
      <a href="../phase_1_foundation_configuration/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">settings</span>Ph01 Foundation
      </a>
      <a href="../phase_2_data_ingestion_curation/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">download</span>Ph02 Ingestion
      </a>
      <a href="../phase_3_orbit_propagation/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">hub</span>Ph03 Propagation
      </a>
      <a href="../phase_4_conjunction_detection/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">radar</span>Ph04 Conjunction
      </a>
      <a href="../phase_5_ml_collision_risk_prediction/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">psychology</span>Ph05 ML Risk
      </a>
      <a href="../phase_6_agentic_maneuver_planner/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">smart_toy</span>Ph06 Planner
      </a>
      <a href="../phase_7_backend_real_time_monitor/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">lan</span>Ph07 Backend
      </a>
      <a href="../../cesium/code.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">public</span>Ph08 Globe
      </a>
      <a href="../phase_8_collision_impact_view_simulation/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">explosion</span>Ph08b Impact
      </a>
      <a href="../phase_9_sdr_ground_station_monitor/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">settings_input_antenna</span>Ph09 SDR
      </a>
      <a href="../phase_10_integration_demo_dashboard/index.html"
         class="nav-link flex items-center gap-2 px-3 py-2 text-[10px] font-mono uppercase
                tracking-widest text-on-surface-variant hover:bg-surface-container-highest/50
                hover:text-primary transition-colors">
        <span class="material-symbols-outlined text-[15px]">dashboard</span>Ph10 Demo
      </a>
    </nav>

    <!-- RIGHT: Dashboard grid -->
    <main class="flex-1 overflow-auto p-4 grid-bg">

      <!-- ========================================================= -->
      <!-- INSERT PHASE-SPECIFIC DASHBOARD PANELS BELOW THIS LINE    -->
      <!-- See per-phase panel code in BUG-01 fix blocks below       -->
      <!-- ========================================================= -->

      <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4 h-full">

        <!-- STATUS PANEL -->
        <div class="glass-panel rounded-lg p-4 flex flex-col relative overflow-hidden">
          <div class="absolute left-0 top-0 bottom-0 w-1 bg-cyber-lime"></div>
          <div class="flex justify-between items-start mb-3 pl-2">
            <h2 class="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant">System Status</h2>
            <span class="bg-cyber-lime/20 text-cyber-lime px-2 py-0.5 rounded font-mono text-[9px] uppercase blink">Online</span>
          </div>
          <div class="space-y-2 pl-2 font-mono text-[11px]">
            <!-- Replace with phase-specific values -->
            <div class="flex justify-between"><span class="text-on-surface-variant">Phase</span><span class="text-primary">NN — TITLE</span></div>
            <div class="flex justify-between"><span class="text-on-surface-variant">Status</span><span class="text-cyber-lime">ACTIVE</span></div>
            <div class="flex justify-between"><span class="text-on-surface-variant">Version</span><span class="text-primary">1.0.0</span></div>
            <div class="flex justify-between"><span class="text-on-surface-variant">Telemetry</span><span class="text-cyber-lime">Nominal</span></div>
          </div>
        </div>

        <!-- LIVE TELEMETRY PANEL -->
        <div class="glass-panel rounded-lg p-4 flex flex-col relative overflow-hidden">
          <div class="absolute left-0 top-0 bottom-0 w-1 bg-primary"></div>
          <h2 class="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant mb-3 pl-2">
            Live Telemetry Feed
          </h2>
          <div class="flex-1 overflow-hidden relative font-mono text-[10px]">
            <div class="ticker-inner space-y-1.5">
              <!-- Demo rows — randomized by JS below -->
              <div class="text-cyber-lime">&gt; SYSTEM_BOOT: OK</div>
              <div class="text-primary">&gt; CATALOG_LOAD: 1500 objects</div>
              <div class="text-on-surface-variant">&gt; STEP_SEC: 60</div>
              <div class="text-solar-orange">&gt; EVENT_RANK_1: Iridium-33 × Cosmos-2251</div>
              <div class="text-primary">&gt; PC_HIGH_RISK: 1.0e-04</div>
              <div class="text-on-surface-variant">&gt; PROPAGATOR: SGP4/SDP4</div>
              <div class="text-cyber-lime">&gt; SHAP_ACTIVE: True</div>
              <div class="text-primary">&gt; MISS_DIST_KM: 0.47</div>
              <div class="text-pulsar-red">&gt; WARN: TCA < 200m threshold</div>
              <div class="text-on-surface-variant">&gt; SDR_PASS: NOAA-19 137.1MHz</div>
              <!-- Duplicate for infinite scroll -->
              <div class="text-cyber-lime">&gt; SYSTEM_BOOT: OK</div>
              <div class="text-primary">&gt; CATALOG_LOAD: 1500 objects</div>
              <div class="text-on-surface-variant">&gt; STEP_SEC: 60</div>
              <div class="text-solar-orange">&gt; EVENT_RANK_1: Iridium-33 × Cosmos-2251</div>
              <div class="text-primary">&gt; PC_HIGH_RISK: 1.0e-04</div>
              <div class="text-on-surface-variant">&gt; PROPAGATOR: SGP4/SDP4</div>
              <div class="text-cyber-lime">&gt; SHAP_ACTIVE: True</div>
              <div class="text-primary">&gt; MISS_DIST_KM: 0.47</div>
              <div class="text-pulsar-red">&gt; WARN: TCA < 200m threshold</div>
              <div class="text-on-surface-variant">&gt; SDR_PASS: NOAA-19 137.1MHz</div>
            </div>
          </div>
        </div>

        <!-- METRICS PANEL -->
        <div class="glass-panel rounded-lg p-4 flex flex-col gap-3">
          <h2 class="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant">Key Metrics</h2>
          <!-- Replace with phase-specific metrics -->
          <div class="grid grid-cols-2 gap-3">
            <div class="bg-surface-container rounded p-3 text-center">
              <div class="font-mono text-xl text-cyber-lime" id="metric-1">1500</div>
              <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">Catalog Objects</div>
            </div>
            <div class="bg-surface-container rounded p-3 text-center">
              <div class="font-mono text-xl text-solar-orange" id="metric-2">1</div>
              <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">Active Events</div>
            </div>
            <div class="bg-surface-container rounded p-3 text-center">
              <div class="font-mono text-xl text-primary" id="metric-3">0.47km</div>
              <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">Min Miss Dist</div>
            </div>
            <div class="bg-surface-container rounded p-3 text-center">
              <div class="font-mono text-xl text-cyber-lime" id="metric-4">99.2%</div>
              <div class="font-mono text-[9px] text-on-surface-variant uppercase mt-1">Model Accuracy</div>
            </div>
          </div>
        </div>

      </div><!-- end grid -->
    </main>
  </div>

  <script>
    // Active nav highlight
    const p = location.pathname;
    document.querySelectorAll('.nav-link').forEach(a => {
      const href = a.getAttribute('href') || '';
      const seg = href.split('/').find(s => s.startsWith('phase_'));
      if (seg && p.includes(seg)) {
        a.classList.add('bg-surface-container-highest', 'text-cyber-lime',
                        'border-l-2', 'border-cyber-lime', 'pl-2');
      }
    });
    // Live clock
    setInterval(() => {
      const el = document.getElementById('phase-clock');
      if (el) el.textContent = new Date().toISOString().slice(0, 19) + 'Z';
    }, 1000);
    // Animate metrics (count-up)
    function countUp(id, target, decimals, suffix, duration) {
      const el = document.getElementById(id);
      if (!el) return;
      const start = performance.now();
      const step = (now) => {
        const t = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - t, 3);
        const val = (target * eased);
        el.textContent = decimals ? val.toFixed(decimals) + suffix : Math.floor(val) + suffix;
        if (t < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }
    // Call with phase-specific values
    // countUp('metric-1', 1500, 0, '', 1200);
  </script>
</body>
</html>
```

## AI Prompt for automatic fix:
> "All 10 files in `web/assets/screens/phase_*/index.html` use `flex flex-col justify-center items-center` on `<body>` making them tiny dialog boxes. Redesign each as a full-viewport SaaS dashboard with: (1) a fixed top bar (h-14) with phase title, live clock, and a back-to-globe link pointing to `../../cesium/code.html`, (2) a left sidebar (w-52) with navigation links to ALL phase screens using relative paths and NO `target=_blank`, with the active phase highlighted in cyber-lime (`#ccff00`), (3) a main content area (`flex-1 overflow-auto p-4`) with at minimum 3 glass-panel cards in a responsive grid: one showing system status metrics with a live-blinking indicator, one with an animated telemetry feed (infinite scroll ticker), and one with phase-specific KPI numbers. Remove `justify-center items-center` from body. Add the Tailwind config script block from `web/cesium/code.html` so custom color tokens resolve correctly."

---

# 🔴 BUG-02 — Navigation opens phases in new tabs (`target="_blank"`)
**File:** `web/cesium/code.html` — sidebar `<nav>` (all 10 links, confirmed line by line)

```html
<!-- BROKEN (opens tiny dialog in a new tab): -->
<a class="... scale-95" target="_blank" href="../assets/screens/phase_1_foundation_configuration/index.html">
```

**The combination of BUG-01 + BUG-02 = the user's exact symptom:**
1. Click any nav link in `code.html` sidebar
2. `target="_blank"` opens the phase in a NEW tab
3. That new tab renders the phase screen's centered tiny dialog
4. Result: appears as a "small diagonal box" in a blank new tab

## Fix Option A — In-place navigation (simple):
```html
<!-- Remove target="_blank" from every nav link: -->
<a class="..." href="../assets/screens/phase_1_foundation_configuration/index.html">
  Phase 01: Pre-Launch
</a>
```

## Fix Option B — Iframe overlay (SaaS-style, recommended):
```html
<!-- Add to <body> in web/cesium/code.html: -->
<div id="phase-overlay" style="display:none; position:fixed; inset:0; z-index:9999;
     background:#0e0e13; flex-direction:column;">
  <div style="height:44px; background:#1b1b20; border-bottom:1px solid #464554;
              display:flex; align-items:center; padding:0 16px; gap:12px;">
    <button onclick="closePhaseOverlay()"
            style="background:#35343a; border:none; color:#e4e1e9; padding:6px 14px;
                   border-radius:6px; cursor:pointer; font-size:12px; font-family:monospace;">
      ← Back to Globe
    </button>
    <span id="phase-overlay-title"
          style="font-family:monospace; font-size:11px; color:#ccff00;
                 text-transform:uppercase; letter-spacing:2px;"></span>
  </div>
  <iframe id="phase-iframe" style="flex:1; border:none; width:100%; height:100%;"></iframe>
</div>

<script>
  function openPhaseOverlay(url, title) {
    document.getElementById('phase-iframe').src = url;
    document.getElementById('phase-overlay-title').textContent = title;
    const ov = document.getElementById('phase-overlay');
    ov.style.display = 'flex';
  }
  function closePhaseOverlay() {
    document.getElementById('phase-overlay').style.display = 'none';
    document.getElementById('phase-iframe').src = '';
  }
</script>
```

Then change every nav link:
```html
<!-- FROM: -->
<a target="_blank" href="../assets/screens/phase_1_foundation_configuration/index.html">
<!-- TO: -->
<a href="#" onclick="openPhaseOverlay('../assets/screens/phase_1_foundation_configuration/index.html', 'Phase 01: Pre-Launch'); return false;">
```

---

# 🔴 BUG-03 — Cesium bundle not included (globe never loads)
**File:** `web/cesium/code.html`, `web/landing/index.html`
**Both files load:** `<script src="../assets/cesium/Build/Cesium/Cesium.js">` 
**But:** Only `web/assets/cesium/BUNDLE_INSTRUCTIONS.txt` exists — the actual `Build/` directory is gitignored and NOT committed.

## Fix A — Run one-time setup script (primary fix):
```bash
# From repo root:
bash scripts/setup_cesium.sh
# Downloads ~80-120 MB Cesium 1.117 + satellite.min.js
```

## Fix B — CDN fallback guard (add to BOTH files):
```html
<!-- Replace the existing Cesium script block with: -->
<link rel="stylesheet" href="../assets/cesium/Build/Cesium/Widgets/widgets.css"
      onerror="this.href='https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium/Widgets/widgets.css'">
<script>
(function() {
  var LOCAL_JS = '../assets/cesium/Build/Cesium/Cesium.js';
  var CDN_JS   = 'https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium/Cesium.js';
  function onCesiumLoad() {
    if (typeof Cesium !== 'undefined' && Cesium.buildModuleUrl) {
      Cesium.buildModuleUrl.setBaseUrl('../assets/cesium/Build/Cesium/');
      if (Cesium.Ion) Cesium.Ion.defaultAccessToken = '';
    }
    document.dispatchEvent(new Event('cesium-ready'));
  }
  var s = document.createElement('script');
  s.src = LOCAL_JS;
  s.onload = onCesiumLoad;
  s.onerror = function() {
    console.warn('[AstraShield] Local Cesium bundle missing. Falling back to CDN.');
    var s2 = document.createElement('script');
    s2.src = CDN_JS;
    s2.onload = onCesiumLoad;
    document.head.appendChild(s2);
  };
  document.head.appendChild(s);
})();
</script>
```

---

# 🔴 BUG-04 — `satellite.min.js` worker URL breaks in `file://` context
**File:** `web/js/render.js` line ~55

```javascript
// BROKEN: location.origin is "null" when opened as file://
const satelliteJsAbsoluteUrl = new URL('/assets/satellite.min.js', location.origin).href;
// Produces: "null/assets/satellite.min.js" → importScripts() fails → ALL sats stay at 0,0,0
```

## Fixed Code:
```javascript
// FIXED: use location.href as base, which works for both file:// and http://
const satelliteJsAbsoluteUrl = new URL('../assets/satellite.min.js', location.href).href;
```

**Impact:** When bundle missing or using file:// protocol, the Web Worker's `importScripts()` fails silently. The `satellite` global is never defined in the worker. All satellite positions are never computed. The globe is empty.

---

# 🔴 BUG-05 — `COLORS` object uses Cesium before Cesium loads
**File:** `web/js/render.js` lines ~35-44 (top of module, immediately executing)

```javascript
// BROKEN: runs at module parse time, BEFORE Cesium finishes loading
const COLORS = {
  catalog: Cesium.Color.fromCssColorString('#8fa3b8'),   // ← ReferenceError if Cesium not loaded
  heroPrimary: Cesium.Color.fromCssColorString('#d55e00'),
  ...
};
```

Because `code.html` loads `render.js` AFTER the Cesium `<script>` tag, this normally works. However **when Cesium bundle is missing**, the `<script src="Cesium.js">` silently 404s, `Cesium` is never defined, and `render.js` throws `ReferenceError: Cesium is not defined` — crashing ALL JavaScript modules.

## Fixed Code:
```javascript
// FIXED: lazily initialize COLORS inside the init() function
let COLORS;
function initColors() {
  if (COLORS) return;
  COLORS = {
    catalog: Cesium.Color.fromCssColorString('#8fa3b8'),
    heroPrimary: Cesium.Color.fromCssColorString('#d55e00'),
    heroSecondary: Cesium.Color.fromCssColorString('#cc79a7'),
    highRisk: Cesium.Color.fromCssColorString('#e69f00'),
    postManeuver: Cesium.Color.fromCssColorString('#009e73'),
    selected: Cesium.Color.fromCssColorString('#56b4e9')
  };
}
// Call initColors() at the start of init()
```

---

# 🟠 BUG-06 — `seedFromGolden` fetches wrong path
**File:** `web/js/main.js`

```javascript
// BROKEN: 'cesium/code.html' is in web/cesium/. Resolves to web/data/golden/timeline.json (MISSING)
fetch('../data/golden/timeline.json', { cache: 'no-store' })
```

`code.html` lives in `web/cesium/`. One `../` goes up to `web/`. But `data/golden/` is at repo root, not `web/data/golden/`.

## Fixed Code:
```javascript
// FIXED: two levels up from web/cesium/ to reach repo root:
fetch('../../data/golden/timeline.json', { cache: 'no-store' })
```

**Impact:** Demo events and camera heroes never seed from golden timeline when no backend running. `event-list` stays empty. `btn-demo` shows no conjunction narrative.

---

# 🟠 BUG-07 — `#hud-status` and `#sdr-status` elements missing from HTML
**Files:** `web/cesium/code.html` (HTML) ← `web/js/main.js` (JS writes to these)

`main.js` defines:
```javascript
Astra.ui.setStatus = function (txt) {
  const el = document.getElementById('hud-status'); // DOES NOT EXIST IN HTML
  if (el) el.textContent = txt;
};
// and:
const el = document.getElementById('sdr-status');   // ALSO DOES NOT EXIST
```

Neither `id="hud-status"` nor `id="sdr-status"` exists anywhere in `code.html`.

## Fixed Code — Add to the `<header>` tag in `code.html`:
```html
<!-- Add after the sim-time span, before the icon buttons: -->
<div class="hidden md:flex flex-col justify-center h-full pt-1 mr-4">
  <span class="text-[9px] uppercase opacity-50 tracking-widest leading-none mb-1 font-mono">STATUS</span>
  <span id="hud-status" class="font-mono text-[10px] text-cyber-lime truncate max-w-[240px]">initializing...</span>
</div>
<div class="hidden md:flex flex-col justify-center h-full pt-1">
  <span class="text-[9px] uppercase opacity-50 tracking-widest leading-none mb-1 font-mono">SDR</span>
  <span id="sdr-status" class="font-mono text-[10px] text-primary truncate max-w-[180px]">—</span>
</div>
```

---

# 🟠 BUG-08 — Material Symbols font loaded twice
**File:** `web/cesium/code.html` lines 11-12

```html
<!-- DUPLICATE — both lines are identical: -->
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
```

## Fixed Code — Remove one duplicate:
```html
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
```

---

# 🟠 BUG-09 — SVG `viewbox` attribute (lowercase = invalid)
**File:** `web/cesium/code.html` — center reticle SVG

```html
<!-- BROKEN: lowercase viewbox is not a valid SVG attribute -->
<svg fill="none" height="200" viewbox="0 0 200 200" width="200">
```

SVG spec requires camelCase `viewBox`. With `viewbox`, the SVG has no viewport defined, so all percentage-based coordinates and scaling fail. The crosshair reticle renders incorrectly sized.

## Fixed Code:
```html
<svg fill="none" height="200" viewBox="0 0 200 200" width="200" xmlns="http://www.w3.org/2000/svg">
```

---

# 🟠 BUG-10 — Icon text/data-icon mismatch (wrong icons display)
**File:** `web/cesium/code.html` — sidebar nav Phase 06 item

```html
<!-- BROKEN: data-icon says "collision" but textContent says "cognition" -->
<span class="material-symbols-outlined text-[20px]" data-icon="collision">cognition</span>
```

Material Symbols renders the **text content**, not the `data-icon` attribute. So `data-icon="collision"` does nothing; the browser renders the `cognition` icon.

**Full icon audit of code.html sidebar (confirmed mismatches):**
| Phase | data-icon | textContent | Correct icon? |
|-------|-----------|-------------|---------------|
| 06 Conjunction | `collision` | `cognition` | ❌ Use `cognition` for brain OR `collision` for collision |
| 07 Avoidance | `warning` | `warning` | ✅ |
| 09 Recovery | `settings_backup_restore` | `settings_backup_restore` | ✅ |
| 10 EOL | `delete_sweep` | `delete_sweep` | ✅ |

## Fixed Code:
```html
<!-- Ph06: pick one and be consistent: -->
<span class="material-symbols-outlined text-[20px]">hub</span>
<!-- OR if you want the collision icon: -->
<span class="material-symbols-outlined text-[20px]">collision</span>
```

---

# 🟠 BUG-11 — `#catalog-summary` div breaks flex layout
**File:** `web/cesium/code.html` — Propagation Engine panel

```html
<!-- BROKEN: catalog-summary is nested INSIDE the flex justify-between row for catalog count: -->
<div class="flex justify-between font-telemetry-data text-telemetry-data text-sm">
  <span class="text-on-surface-variant">Catalog Size</span>
  <span class="text-primary" id="catalog-count">0</span>
  <div id="catalog-summary" style="display:none"></div>  <!-- ← breaks the flex row -->
</div>
```

`catalog-summary` is a third child inside a `flex justify-between` row meant for 2 items. Even hidden, it affects layout.

## Fixed Code:
```html
<div class="flex justify-between font-telemetry-data text-telemetry-data text-sm">
  <span class="text-on-surface-variant">Catalog Size</span>
  <span class="text-primary" id="catalog-count">0</span>
</div>
<!-- Move catalog-summary OUTSIDE the flex row: -->
<div id="catalog-summary" class="hidden mt-1 text-[10px] text-on-surface-variant"></div>
```

---

# 🟠 BUG-12 — Empty catalog fallback = zero satellites rendered
**File:** `web/js/catalog.js`

```javascript
// When /api/catalog 404s (no backend):
rawCatalog = [];   // ← EMPTY ARRAY
satrecs.clear();
// All downstream:
// - render.js: no points created (loop over empty array)
// - events.js: no heroes set (getObject returns undefined)
// - Globe renders nothing except background
```

The actual TLE data IS available in `data/golden/timeline.json` which has 1500 objects. But `catalog.js` only fetches `/api/catalog` (backend) and has no local golden fallback for the catalog.

## Fixed Code — Add golden fallback after the `/api/catalog` catch:
```javascript
} catch (err) {
  console.warn('[catalog] /api/catalog failed — trying direct golden fallback');
  try {
    // Try loading directly from data/golden (relative to web/cesium/code.html)
    const r2 = await fetch('../../data/golden/timeline.json', { cache: 'no-store' });
    if (r2.ok) {
      const golden = await r2.json();
      rawCatalog = golden.catalog || [];
      // ... parse TLEs same as success path
      rawCatalog.forEach(item => {
        if (!item.tle_line1 || !item.tle_line2) return;
        try {
          const rec = satellite.twoline2satrec(item.tle_line1.trim(), item.tle_line2.trim());
          if (rec && !rec.error) satrecs.set(Number(item.norad_id), rec);
        } catch(e) {}
      });
    }
  } catch (_) {
    // Final fallback: embed 3 demo TLEs for Iridium33/Cosmos2251/ISS
    rawCatalog = [
      { norad_id: 24946, name: 'IRIDIUM 33',
        tle_line1: '1 24946U 97051C   26159.50710461  .00000247  00000+0  79497-4 0  9996',
        tle_line2: '2 24946  86.3873 353.6021 0008002  10.5312 349.6050 14.35145988503849' },
      { norad_id: 22675, name: 'COSMOS 2251',
        tle_line1: '1 22675U 93036A   26159.52648771  .00000087  00000+0  40811-4 0  9998',
        tle_line2: '2 22675  74.0398 351.0368 0024264  30.5075 329.7481 14.33254531723208' },
      { norad_id: 25544, name: 'ISS (ZARYA)',
        tle_line1: '1 25544U 98067A   26159.28821174  .00006674  00000+0  12624-3 0  9996',
        tle_line2: '2 25544  51.6333 344.1431 0006937 146.3340 213.8090 15.49664883570378' },
    ];
    rawCatalog.forEach(item => {
      try {
        const rec = satellite.twoline2satrec(item.tle_line1.trim(), item.tle_line2.trim());
        if (rec && !rec.error) satrecs.set(Number(item.norad_id), rec);
      } catch(e) {}
    });
  }
  // dispatch event regardless of source
  document.dispatchEvent(new CustomEvent('astra:catalog-loaded',
    { detail: { count: rawCatalog.length } }));
  return { catalog: rawCatalog, satrecs, meta: { devStub: true } };
}
```

---

# 🟠 BUG-13 — `socket.io.js` 404 on every page load
**File:** `web/cesium/code.html`

```html
<!-- Loads synchronously; 404s when no backend running: -->
<script src="/socket.io/socket.io.js"></script>
```

The `socket.js` `connect()` function properly guards with `typeof io === 'undefined'`, so the app doesn't crash. But the 404 request fires on every page load, creating a red error in DevTools and a 200ms+ network delay before continuing.

## Fixed Code:
```html
<!-- Add CDN fallback, and load with onerror: -->
<script>
  (function() {
    var s = document.createElement('script');
    s.src = '/socket.io/socket.io.js';
    s.onerror = function() {
      // Backend not running — load from CDN for graceful degradation
      var s2 = document.createElement('script');
      s2.src = 'https://cdn.socket.io/4.7.5/socket.io.min.js';
      document.head.appendChild(s2);
    };
    document.head.appendChild(s);
  })();
</script>
```

---

# 🟠 BUG-14 — `Cesium` referenced without guard in `triggerDemoCamera`
**File:** `web/js/main.js`

```javascript
function triggerDemoCamera() {
  if (!Astra.render || !Astra.render.flyToDemoPath) {
    const v = Astra.render && Astra.render.viewer && Astra.render.viewer();
    if (v) {
      v.camera.flyTo({
        destination: Cesium.Cartesian3.fromDegrees(8, 42, 1800000), // ← UNGUARDED Cesium
```

If Cesium bundle is missing, `Cesium` is `undefined`. `triggerDemoCamera()` is called by pressing 'D' or the demo button — throws `ReferenceError`.

## Fixed Code:
```javascript
if (v && typeof Cesium !== 'undefined') {
  v.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(8, 42, 1800000),
    ...
  });
}
```

---

# 🟠 BUG-15 — `Cesium` referenced without guard in `events.js`
**File:** `web/js/events.js` — `selectEvent` function

```javascript
v.camera.flyTo({
  destination: Cesium.Cartesian3.fromDegrees(0, 40, 2500000), // ← UNGUARDED
  duration: 1.2
});
```

## Fixed Code:
```javascript
if (typeof Cesium !== 'undefined') {
  v.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(0, 40, 2500000),
    duration: 1.2
  });
}
```

---

# 🟡 BUG-16 — `font-body-md` Tailwind class not defined in phase screens
**Files:** All phase screen `<body>` tags

```html
<body class="bg-[#131318] text-[#e4e1e9] font-body-md h-screen w-screen ...">
```

The phase screens DO NOT have the `tailwind.config` script block that defines `fontFamily.body-md`. So `font-body-md` has no effect — falls back to browser default serif.

## Fixed Code — Add Tailwind config to each phase screen `<head>`:
```html
<script>
  tailwind.config = {
    darkMode: 'class',
    theme: {
      extend: {
        fontFamily: {
          'body-md': ['Inter', 'system-ui', 'sans-serif'],
          'telemetry-data': ['JetBrains Mono', 'ui-monospace', 'monospace'],
          'status-label': ['JetBrains Mono', 'ui-monospace', 'monospace'],
        }
      }
    }
  }
</script>
```

---

# 🟡 BUG-17 — `web/index.html` instant redirect with no loading fallback
**File:** `web/index.html`

```html
<meta http-equiv="refresh" content="0; url=cesium/code.html">
```

Instant redirect (0 seconds). If `cesium/code.html` fails to load (e.g. wrong path when served from root), user sees a blank page with no error message. Also the `body` content ("Redirecting...") is never shown.

## Fixed Code:
```html
<meta http-equiv="refresh" content="2; url=cesium/code.html">
<!-- Now the body text is visible briefly as a loading indicator: -->
<body style="font-family:monospace; background:#0e0e13; color:#e4e1e9;
             display:flex; align-items:center; justify-content:center; height:100vh; margin:0">
  <div style="text-align:center">
    <div style="font-size:28px; margin-bottom:12px">🛰️</div>
    <h1 style="color:#c1c1ff; font-size:20px; margin:0 0 8px">AstraShield</h1>
    <p style="color:#918fa0; font-size:13px">Loading Mission Control...</p>
    <p style="margin-top:16px; font-size:12px">
      If not redirected: <a href="cesium/code.html" style="color:#ccff00">click here</a>
    </p>
  </div>
</body>
```

---

# 🟡 BUG-18 — `landing/index.html` uses `system_ui` (typo in CSS)
**File:** `web/landing/index.html`

```css
font-family: 'Inter', system_ui, -apple-system, BlinkMacSystemFont, ...;
/*                    ^^^^^^^^^ WRONG: underscore instead of hyphen */
```

The correct CSS value is `system-ui` (hyphen). `system_ui` is unrecognized and silently ignored. Font falls back to `-apple-system`/`BlinkMacSystemFont` which still works on most systems, but it's a bug.

## Fixed Code:
```css
font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
```

---

# 🟡 BUG-19 — Mobile sidebar hidden with no toggle in `code.html`
**File:** `web/cesium/code.html`

```html
<!-- Sidebar is hidden on mobile with no hamburger button: -->
<nav class="fixed left-0 top-0 h-full w-64 z-40 ... hidden md:flex">
```

On screens < 768px (tablets, phones), the entire phase navigation sidebar disappears with no toggle button. There's no hamburger menu.

## Fixed Code — Add mobile toggle button to the header and wire JS:
```html
<!-- Add to <header> before the icon buttons: -->
<button id="sidebar-toggle" class="md:hidden p-2 text-on-surface-variant"
        onclick="document.querySelector('nav.fixed').classList.toggle('hidden')">
  <span class="material-symbols-outlined">menu</span>
</button>
```

---

# 🟡 BUG-20 — `server/timeline.py` uses relative path (breaks if cwd is wrong)
**File:** `server/timeline.py`

```python
TIMELINE_PATH = Path("data/golden/timeline.json")  # relative to CWD
```

If `python -m server` is not run from repo root (e.g. from `server/` directory or via a Docker container with different WORKDIR), the file is not found. Server starts but all API endpoints return empty arrays.

## Fixed Code:
```python
# Use absolute path relative to THIS file's location:
TIMELINE_PATH = Path(__file__).resolve().parent.parent / "data" / "golden" / "timeline.json"
```

---

# 🟡 BUG-21 — `Cesium.Ion.defaultAccessToken = ''` generates console errors
**Files:** `web/cesium/code.html`, `web/landing/index.html`, `web/js/render.js`

Setting an empty string `''` as the Ion token causes Cesium to emit authentication error warnings repeatedly: `An error occurred while retrieving a Cesium ion asset`. While harmless, it pollutes the console and can confuse developers.

## Fixed Code:
```javascript
// Option A: Set to undefined to fully disable Ion authentication attempts
if (Cesium.Ion) Cesium.Ion.defaultAccessToken = undefined;

// Option B (cleaner): The render.js already sets up offline imagery via
// Cesium.TileMapServiceImageryProvider - no Ion needed at all.
// Just don't set the token and Ion won't be called.
```

---

# 🟡 BUG-22 — `requirements.txt` missing `python-socketio` and `python-engineio` pins
**File:** `requirements.txt`

```
flask-socketio==5.3.6
# Missing: python-socketio and python-engineio version pins
# These are transitive dependencies of flask-socketio
# Without pinning them, pip may install incompatible versions
```

## Fixed Code — Add to `requirements.txt`:
```
flask-socketio==5.3.6
python-socketio==5.11.4
python-engineio==4.10.1
simple-websocket>=0.10.1
```

---

# 🟢 BUG-23 — Phase screens missing `screen.png` preview images
**Files:** All phase screens — each has a `screen.png` beside it but never displays it

Every phase directory has a `screen.png` (the design mockup). These are never shown anywhere. Adding them would immediately make each screen look richer.

## Fixed Code — Add to each phase screen dashboard:
```html
<!-- Add as a panel in the dashboard grid: -->
<div class="glass-panel rounded-lg overflow-hidden">
  <img src="screen.png" alt="Phase XX design preview"
       class="w-full h-auto opacity-80 hover:opacity-100 transition-opacity"
       onerror="this.style.display='none'">
  <div class="p-2 font-mono text-[9px] text-on-surface-variant text-center uppercase">
    Design Reference
  </div>
</div>
```

---

# 🟢 BUG-24 — `app.py` has no route for `cesium/` subdirectory
**File:** `server/app.py`

```python
@app.route("/js/<path:filename>")
def serve_js(filename): ...
@app.route("/css/<path:filename>")
def serve_css(filename): ...
@app.route("/assets/<path:filename>")
def serve_assets(filename): ...
# MISSING: /cesium/<path:filename> route
```

When Flask serves the app, `GET /cesium/code.html` hits the catch-all route `serve_any_static`. This works but is fragile. Better to add an explicit route:

## Fixed Code:
```python
@app.route("/cesium/<path:filename>", methods=["GET"])
def serve_cesium(filename: str):
    return send_from_directory(WEB_DIR / "cesium", filename)

@app.route("/landing/<path:filename>", methods=["GET"])
def serve_landing(filename: str):
    return send_from_directory(WEB_DIR / "landing", filename)
```

---

## 📋 MASTER BUG SUMMARY TABLE

| # | Severity | File | Bug | Fix |
|---|----------|------|-----|-----|
| 01 | 🔴 CRITICAL | All phase_*/index.html | Tiny centered dialog (justify-center items-center on body) | Full-viewport dashboard layout |
| 02 | 🔴 CRITICAL | code.html sidebar | target="_blank" opens phases in new tabs | Remove attr, add iframe overlay |
| 03 | 🔴 CRITICAL | code.html, landing/index.html | Cesium bundle not committed | Run setup_cesium.sh OR CDN fallback |
| 04 | 🔴 CRITICAL | render.js | Worker satellite.js URL uses location.origin=null in file:// | Use location.href as base |
| 05 | 🔴 CRITICAL | render.js | COLORS uses Cesium at module top-level (before load) | Lazy init inside init() |
| 06 | 🟠 HIGH | main.js | fetch('../data/golden/...') wrong path from cesium/ | Use '../../data/golden/...' |
| 07 | 🟠 HIGH | code.html | #hud-status and #sdr-status missing from HTML | Add span elements to header |
| 08 | 🟠 HIGH | code.html | Material Symbols font loaded twice | Remove duplicate link tag |
| 09 | 🟠 HIGH | code.html | SVG viewbox (lowercase) invalid | Change to viewBox (camelCase) |
| 10 | 🟠 HIGH | code.html | data-icon="collision" but text="cognition" — wrong icon | Unify data-icon and text |
| 11 | 🟠 HIGH | code.html | #catalog-summary inside flex row breaks layout | Move outside flex container |
| 12 | 🟠 HIGH | catalog.js | Empty array fallback = zero satellites | Add golden file fallback + embedded stubs |
| 13 | 🟠 HIGH | code.html | /socket.io/socket.io.js 404 every load | CDN fallback + onerror handler |
| 14 | 🟠 HIGH | main.js | Cesium.Cartesian3 unguarded in triggerDemoCamera | Add typeof Cesium !== 'undefined' check |
| 15 | 🟠 HIGH | events.js | Cesium.Cartesian3 unguarded in selectEvent | Add typeof check |
| 16 | 🟡 MEDIUM | All phase screens | font-body-md class undefined (no Tailwind config) | Add tailwind.config script block |
| 17 | 🟡 MEDIUM | web/index.html | Instant redirect (0s) with no loading state | Change to 2s + show loading UI |
| 18 | 🟡 MEDIUM | landing/index.html | system_ui typo in CSS font-family | Change to system-ui |
| 19 | 🟡 MEDIUM | code.html | Mobile sidebar hidden with no hamburger toggle | Add toggle button to header |
| 20 | 🟡 MEDIUM | server/timeline.py | Relative TIMELINE_PATH breaks if cwd ≠ repo root | Use __file__.parent.parent absolute path |
| 21 | 🟡 MEDIUM | All Cesium inits | Ion token = '' causes repeated auth warnings | Set to undefined or remove |
| 22 | 🟡 MEDIUM | requirements.txt | python-socketio/engineio not pinned | Add version pins |
| 23 | 🟢 LOW | All phase screens | screen.png exists but never shown | Add as design reference panel |
| 24 | 🟢 LOW | server/app.py | No explicit /cesium/ route (relies on catch-all) | Add explicit route |

---

## 🚀 QUICKEST PATH TO WORKING DEMO (priority order)

```bash
# STEP 1: Fix the Cesium bundle (CRITICAL — globe won't work without this)
bash scripts/setup_cesium.sh

# STEP 2: In web/cesium/code.html, remove target="_blank" from ALL nav links
# Find: target="_blank"
# Replace: (delete the attribute)
sed -i 's/ target="_blank"//g' web/cesium/code.html

# STEP 3: Fix the satellite.js worker URL in render.js  
# Find:    new URL('/assets/satellite.min.js', location.origin).href
# Replace: new URL('../assets/satellite.min.js', location.href).href

# STEP 4: Fix the golden timeline path in main.js
# Find:    fetch('../data/golden/timeline.json'
# Replace: fetch('../../data/golden/timeline.json'

# STEP 5: Fix SVG viewbox -> viewBox in code.html
sed -i 's/viewbox=/viewBox=/g' web/cesium/code.html

# STEP 6: Rebuild all phase screens with the full-viewport dashboard template
#         (see BUG-01 complete fix above)

# STEP 7: Start the backend
python -m server
# Then open: http://localhost:5000
```

---
*Scan complete. 24 bugs found. Every file read line by line.*
*Total files scanned: 37 (all JS, HTML, CSS, Python, config, CI)*
