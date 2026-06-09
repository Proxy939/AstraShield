# AstraShield Mission Control — Pixel-Perfect UI Recreation Prompts

> **How to use:** Copy each screen's prompt into Cursor, Claude, or any AI coding tool.
> Each prompt is self-contained — it includes the full shared chrome + screen-specific layout.
> All prompts produce a single standalone `.html` file using Tailwind CDN.

---

## GLOBAL DESIGN SYSTEM (Shared across ALL 10 screens)

```
Design Name: AstraShield Mission Control
Aesthetic: "Mission Control Modern" — dark aerospace dashboard,
           glassmorphism panels over deep-space backgrounds

──────────────────────────────────────────
FONTS (load from Google Fonts)
──────────────────────────────────────────
  Hanken Grotesk 400/600/700   → all headings and brand text
  Inter 400/500/600             → body text and descriptions
  JetBrains Mono 400/500/700   → ALL data values, status labels,
                                  telemetry, timestamps
  Material Symbols Outlined     → all icons (variable font)

──────────────────────────────────────────
COLOR PALETTE (exact hex)
──────────────────────────────────────────
  background / surface:              #131318
  surface-container-lowest:          #0e0e13
  surface-container-low:             #1b1b20
  surface-container:                 #1f1f25
  surface-container-high:            #2a292f
  surface-container-highest:         #35343a
  on-surface (body text):            #e4e1e9
  on-surface-variant:                #c7c4d6
  outline:                           #918fa0
  outline-variant:                   #464554
  primary / surface-tint:            #c1c1ff
  primary-container:                 #8283ff
  secondary:                         #c4c5db
  secondary-container:               #444558
  tertiary:                          #ffb86a
  tertiary-container:                #cd7f0c
  CYBER LIME (healthy / active):     #ccff00
  SOLAR ORANGE (warning):            #ff8c00
  PULSAR RED (critical):             #ff3333
  deep-slate:                        #161b22
  orbit-path:                        #4a4a6a

──────────────────────────────────────────
GLASS PANEL STYLE
──────────────────────────────────────────
  background:        rgba(232, 232, 255, 0.05)
  backdrop-filter:   blur(12px)
  border:            1px solid rgba(122, 122, 255, 0.3)
  box-shadow:        0 8px 32px rgba(0,0,0,0.37)

──────────────────────────────────────────
TAILWIND CDN
──────────────────────────────────────────
  <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>

──────────────────────────────────────────
TAILWIND CONFIG (paste verbatim in every screen file)
──────────────────────────────────────────
  tailwind.config = {
    darkMode: "class",
    theme: {
      extend: {
        colors: {
          "surface":                    "#131318",
          "surface-container-lowest":   "#0e0e13",
          "surface-container-low":      "#1b1b20",
          "surface-container":          "#1f1f25",
          "surface-container-high":     "#2a292f",
          "surface-container-highest":  "#35343a",
          "on-surface":                 "#e4e1e9",
          "on-surface-variant":         "#c7c4d6",
          "outline":                    "#918fa0",
          "outline-variant":            "#464554",
          "primary":                    "#c1c1ff",
          "surface-tint":               "#c1c1ff",
          "primary-container":          "#8283ff",
          "secondary":                  "#c4c5db",
          "secondary-container":        "#444558",
          "tertiary":                   "#ffb86a",
          "tertiary-container":         "#cd7f0c",
          "cyber-lime":                 "#ccff00",
          "solar-orange":               "#ff8c00",
          "pulsar-red":                 "#ff3333",
          "deep-slate":                 "#161b22",
          "orbit-path":                 "#4a4a6a",
        },
        borderRadius: {
          DEFAULT: "0.125rem",
          lg:      "0.25rem",
          xl:      "0.5rem",
          full:    "0.75rem",
        },
        fontFamily: {
          "display-hero":   ["Hanken Grotesk", "sans-serif"],
          "headline-md":    ["Hanken Grotesk", "sans-serif"],
          "telemetry-data": ["JetBrains Mono", "monospace"],
          "body-md":        ["Inter", "sans-serif"],
          "status-label":   ["JetBrains Mono", "monospace"],
        },
        fontSize: {
          "display-hero":   ["48px", { lineHeight: "56px" }],
          "headline-lg":    ["32px", { lineHeight: "40px" }],
          "headline-md":    ["24px", { lineHeight: "32px" }],
          "telemetry-data": ["14px", { lineHeight: "20px", letterSpacing: "0.05em" }],
          "body-md":        ["16px", { lineHeight: "24px" }],
          "status-label":   ["12px", { lineHeight: "16px", fontWeight: "700" }],
        },
        spacing: {
          "container-padding": "24px",
          "panel-gap":         "16px",
        },
      }
    }
  }

──────────────────────────────────────────
SHARED CHROME (used on EVERY screen)
──────────────────────────────────────────

=== TOP APP BAR ===
  position:       fixed top-0, full width, z-50
  height:         h-16
  background:     bg-surface-container/60 backdrop-blur-xl
  border-bottom:  border-b border-outline-variant/30
  LEFT side:      brand text "ORBITAL COLLISION AVOIDANCE"
                  font: Hanken Grotesk, text-headline-md, text-primary, tracking-tighter
  RIGHT side:     3 icon buttons — satellite_alt | settings | account_circle
                  color: text-primary, hover:bg-secondary-container/20, rounded-full p-2

=== SIDE NAV BAR ===
  position:       fixed left-0 top-0, full height, w-64, z-40
  display:        hidden md:flex flex-col
  background:     bg-surface-container-low/80 backdrop-blur-lg
  border-right:   border-r border-outline-variant/20
  padding:        pt-20 pb-8 px-4

  HEADER SECTION:
    Avatar:  w-10 h-10 rounded bg-surface-container-high, person icon text-primary
    Name:    "MC-01 OPS" — Hanken Grotesk, text-surface-tint
    Role:    "Orbital Analyst Alpha" — JetBrains Mono, text-[10px], uppercase,
             text-on-surface-variant

  NAV ITEMS (10 phases):
    INACTIVE: flex items-center gap-3 px-3 py-2
              text-on-surface-variant opacity-70
              hover:bg-surface-container-highest/50 hover:text-primary
              font-status-label uppercase tracking-widest
              transition-colors
    ACTIVE:   same + bg-primary-container/20 text-cyber-lime
              border-l-4 border-cyber-lime

    Phase 01: Pre-Launch ........ icon: rocket_launch
    Phase 02: Ascent ............ icon: altitude
    Phase 03: Injection ......... icon: hub
    Phase 04: Deployment ........ icon: space_dashboard
    Phase 05: Station-Keep ...... icon: radar
    Phase 06: Conjunction ....... icon: cognition
    Phase 07: Avoidance ......... icon: warning
    Phase 08: Monitoring ........ icon: query_stats
    Phase 09: Recovery .......... icon: settings_backup_restore
    Phase 10: EOL ............... icon: done_all

  FOOTER (border-t border-outline-variant/20 mt-auto pt-4):
    System Logs link  — icon: terminal
    Support link      — icon: help
    EMERGENCY MANEUVER button:
      w-full, border border-pulsar-red, text-pulsar-red
      hover:bg-pulsar-red/10, font-status-label uppercase tracking-widest
      flex items-center justify-center gap-2, icon: warning

=== MAIN CONTENT WRAPPER ===
  md:ml-64 pt-16          ← offset for fixed sidebar + topbar
  p-[24px]                ← container padding
  min-h-screen
  NO centering, NO max-w-2xl on body — full-width dashboard
```

---

## SCREEN 01 — Phase 01: Pre-Launch (System Architecture & Foundation)

```
BUILD: A full-screen dark aerospace dashboard HTML page.
TITLE: "Phase 01: Pre-Launch — System Architecture & Foundation"
ACTIVE NAV: Phase 01: Pre-Launch (rocket_launch icon)

──────────────────────────────────────────
PAGE HEADER ROW (col-span-12, flex items-center gap-4 mb-6)
──────────────────────────────────────────
  Icon box:  rocket_launch icon in p-3 rounded-lg
             bg-surface-tint/10 border border-surface-tint/20
             box-shadow: 0 0 20px rgba(193,193,255,0.2)
  Heading:   "System Architecture & Foundation"
             Hanken Grotesk, text-headline-lg (32px)
  Sub-text:  "Pre-launch configuration and environment validation checks."
             Inter, text-on-surface-variant

──────────────────────────────────────────
ROW 2: grid grid-cols-12 gap-panel-gap
──────────────────────────────────────────

[ ARCHITECTURE FLOW PANEL — col-span-12 lg:col-span-8 ]
  glass-panel, rounded-xl, p-6, relative overflow-hidden

  Background watermark:
    absolute top-0 right-0 account_tree icon,
    font-size 200px, opacity-5, pointer-events-none, text-surface-tint

  Panel header (flex justify-between mb-8):
    Left:  account_tree icon text-primary + "Architecture Flow" text-surface-tint font-bold
    Right: "SYSTEM IDLE" badge — JetBrains Mono text-[10px] text-cyber-lime
           bg-cyber-lime/10 border border-cyber-lime/30 px-2 py-1

  FLOW DIAGRAM (flex items-center justify-between gap-4 relative):
    Connector line: absolute horizontal, w-full h-px
    bg-gradient-to-r from-surface-tint/80 via-primary/60 to-cyber-lime/80
    box-shadow: 0 0 10px rgba(193,193,255,0.3)

    4 FLOW NODES (each: relative flex flex-col items-center gap-3 p-5
                  bg-surface/80 border rounded-lg backdrop-blur-sm
                  min-w-[160px] text-center):

      Node 1 (border-l-2 border-l-surface-tint):
        Icon circle: database icon, bg-surface-tint/10 text-surface-tint
        Title: "Data Ingest"     JetBrains Mono font-bold text-on-surface
        Sub:   "RAW.TLE.IN"      JetBrains Mono text-[10px] text-on-surface-variant

      Arrow: arrow_forward icon in circle (outline-variant border, bg-surface-container-lowest)

      Node 2 (border-l-2 border-l-primary):
        Icon circle: memory icon, bg-primary/10 text-primary
        Title: "Orbit Propagator" / Sub: "SGP4.ENGINE"

      Arrow: arrow_forward

      Node 3 (border-l-2 border-l-solar-orange):
        Icon circle: radar icon, bg-solar-orange/10 text-solar-orange
        Title: "Conjunction Engine" / Sub: "RISK.EVAL"

      Arrow: arrow_forward

      Node 4 (border-l-2 border-l-cyber-lime):
        Icon circle: dashboard icon, bg-cyber-lime/10 text-cyber-lime
        Title: "Display Client" / Sub: "UI.RENDER"

[ CONFIG VARIABLES PANEL — col-span-12 md:col-span-6 lg:col-span-4 ]
  glass-panel, rounded-xl, p-6

  Panel header (flex justify-between):
    Left:  settings_applications icon text-primary + "config.py" text-surface-tint
    Right: lock icon text-outline-variant

  3 code-block cards (space-y-3,
    each: bg-black/40 border border-outline-variant/10 rounded-lg p-4
    flex justify-between, relative, overflow-hidden):
    Left color bar: absolute left-0 top-0 bottom-0 w-1 rounded-l-lg

    Card 1 (bar: bg-pulsar-red):
      Key:   "PC_HIGH_RISK"      JetBrains Mono text-on-surface-variant text-[13px]
      Value: "1e-4"              JetBrains Mono text-pulsar-red font-bold text-[16px]
                                 text-shadow: 0 0 10px rgba(255,51,51,0.5)
      Label: "Probability of Collision Threshold"
             text-[11px] text-outline-variant mt-1

    Card 2 (bar: bg-solar-orange):
      Key: "SCREEN_DISTANCE_KM" / Value: "5.0" text-solar-orange glow
      Label: "Radial Screening Volume"

    Card 3 (bar: bg-cyber-lime):
      Key: "PROP_DAYS" / Value: "7" text-cyber-lime glow
      Label: "Forward Propagation Window"

──────────────────────────────────────────
ROW 3: grid grid-cols-12 gap-panel-gap
──────────────────────────────────────────

[ ENVIRONMENT STATUS — col-span-12 md:col-span-6 lg:col-span-4 ]
  glass-panel, rounded-xl, p-6

  Header: terminal icon text-primary + "Environment" text-surface-tint font-bold

  Python row (flex items-center gap-3 py-3 border-b border-outline-variant/20):
    Python logo (img or 🐍 emoji in circle bg-[#3d7aab]/20)
    "Python Core" text-on-surface / "v3.11.4" text-cyber-lime JetBrains Mono font-bold

  "Pinned Requirements" label — text-[10px] uppercase tracking-[0.2em] text-outline-variant

  4 dependency rows (each: flex justify-between py-2 border-b border-outline-variant/10):
    numpy   ......  1.24.3  (text-on-surface-variant / text-on-surface JetBrains Mono)
    sgp4    ......  2.23
    skyfield .....  1.46
    fastapi ......  0.100.0

  Button "Verify Dependencies" (mt-4 w-full):
    sync icon + text
    bg-surface-container-highest/30 border border-outline-variant/30
    hover:border-primary/50 hover:bg-surface-container-highest/50
    JetBrains Mono text-[12px] uppercase tracking-widest

[ REPOSITORY MAP — col-span-12 lg:col-span-8 ]
  glass-panel, rounded-xl, p-6

  Header: folder_open icon text-primary + "Repository Map" text-surface-tint

  Inner container (bg-black/20 p-6 rounded-lg border border-outline-variant/10
  grid grid-cols-2 gap-8):

    LEFT col — /engine folder:
      Folder header: folder icon text-surface-tint + "/engine" text-surface-tint font-bold
      File list (pl-6 border-l border-outline-variant/20 space-y-2 mt-2):
        propagator.py, tca_calc.py, covariance.py
        Each: flex items-center gap-2 text-on-surface-variant
        hover:text-primary cursor-pointer
        description icon text-outline-variant

    RIGHT col — two folders:
      /api folder: routes.py, schemas.py
      /ui  folder: cesium_viewer.js

BACKGROUND:
  body bg-surface
  fixed radial-gradient(circle at center,
    rgba(31,31,37,0.9) 0%, rgba(14,14,19,1) 100%)
  tactical grid overlay: 50px spacing,
  rgba(145,143,160,0.03) lines
```

---

## SCREEN 02 — Phase 02: Data Ingestion & Curation

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "Phase 02: Data Ingestion & Curation"
ACTIVE NAV: Phase 02: Ascent (altitude icon)
TOPBAR extras:
  Center: "Phase 02: Data Ingestion & Curation"
          text-cyber-lime font-bold border-b-2 border-cyber-lime pb-1
  Right (before icons): search input, placeholder "Search NORAD ID..."
                        search icon inside, bg-surface-container-highest/50
                        border-outline-variant/30, text-on-surface

BACKGROUND:
  bg-surface-container-lowest
  dot-grid: radial-gradient(circle, rgba(255,255,255,0.8) 1px, transparent 1px)
  background-size: 60px 60px, opacity: 0.3
  radial scrim: transparent center → rgba(14,14,19,0.9) edges

MAIN LAYOUT: h-full pt-20 pb-6 flex flex-row gap-panel-gap
             md:pl-[280px] pr-6  (accounts for sidebar + gap)

──────────────────────────────────────────
LEFT PANEL — w-[340px] flex flex-col gap-panel-gap
──────────────────────────────────────────

Panel A: DATA INGESTION STATUS
  glass-panel, p-5, rounded-lg
  Header (flex justify-between):
    Left:  cloud_download icon text-primary + "DATA INGESTION"
           JetBrains Mono uppercase tracking-widest
    Right: "SYNC ACTIVE" badge — pulsing lime dot (animate-pulse)
           text-cyber-lime bg-cyber-lime/10 border-cyber-lime/30

  Status rows (space-y-3 mt-4):
    Row 1: wifi icon pulsing lime + "CelesTrak GP" text-on-surface
           + "OK (2m ago)" text-cyber-lime JetBrains Mono text-[12px] (right)
    Row 2: wifi_off icon solar-orange + "Space-Track SATCAT"
           + "LAG (15m ago)" text-solar-orange (right)

  Divider + Total (border-t border-outline-variant/20 mt-4 pt-4 flex justify-between):
    "Total Catalog Objects" text-on-surface-variant text-[12px]
    "~1,500" text-primary JetBrains Mono text-[18px] font-bold

Panel B: ORBITAL FILTERS
  glass-panel, p-5, rounded-lg, flex-1
  Header (flex justify-between):
    "ORBITAL FILTERS" + filter_list icon button (hover:bg-surface-container-highest)

  Filter 1 — Altitude Band (km):
    Label: "Altitude Band (km)" + "LEO" badge text-primary/70 border-primary/30
    2 inputs side-by-side (w-full each):
      MIN: value 400 | MAX: value 600
      bg-surface-container border-outline-variant focus:border-cyber-lime
      JetBrains Mono text-center

  Filter 2 — Inclination (deg):
    Label: "Inclination (deg)" + current value "90.0°" text-primary (right)
    Range slider: min=0 max=180 value=90, accent-color: #ccff00
    Tick row: "0° (Eq)" | "90° (Po)" | "180° (Re)"
    text-[10px] text-outline-variant JetBrains Mono

  Filter 3 — Object Type:
    Label: "Object Type" uppercase tracking-widest text-[11px]
    3 checkboxes (form-checkbox text-cyber-lime rounded-sm):
      ✓ Payload   ✓ Debris   □ Rocket Body

  Button "APPLY PARAMETERS" (mt-4 w-full):
    tune icon + text
    bg-primary/10 border border-primary/50 text-primary
    hover:bg-primary/20

──────────────────────────────────────────
RIGHT PANEL — flex-1 flex flex-col gap-panel-gap
──────────────────────────────────────────

HERO CARDS ROW (grid grid-cols-1 xl:grid-cols-2 gap-panel-gap):

  HERO CARD 1 — IRIDIUM 33:
    glass-panel, rounded-lg, p-6, relative overflow-hidden
    border-l-4 border-l-pulsar-red
    hover:shadow-[0_0_30px_rgba(255,51,51,0.15)]

    Background SVG (absolute right-[-40px] top-[-40px] w-[200px] opacity-30):
      Orbital arc + rotating dot (pulsar-red), CSS @keyframes orbit 8s linear infinite

    Top row: "IRIDIUM 33" Hanken Grotesk font-bold text-[22px]
    Sub: "NORAD: 24946 • PAYLOAD" text-on-surface-variant/80 text-[13px]
    Badge (absolute top-4 right-4):
      pulsing dot + "HIGH RISK" text-pulsar-red
      bg-pulsar-red/20 border border-pulsar-red/50 text-[10px] uppercase

    2×2 data grid (mt-4 grid grid-cols-2 gap-2):
      Each cell: bg-surface-container-high/30 border-outline-variant/20
                 p-2.5 rounded flex flex-col
      Apogee:      788.1 km (text-surface-tint)
      Perigee:     766.4 km
      Inclination: 86.4°
      Status cell: "DECAYED (FRAG)" text-solar-orange
                   border-l-2 border-l-solar-orange pl-2

  HERO CARD 2 — COSMOS 2251:
    Same layout, border-l-solar-orange, SVG orbit in solar-orange
    NORAD: 22675, Apogee 808.2 km, Perigee 783.5 km
    Inclination: 74.0°, Status: DECAYED (FRAG)

CATALOG TABLE (glass-panel rounded-lg flex-1 flex flex-col overflow-hidden):
  Header (flex justify-between p-4 border-b border-outline-variant/20):
    Left:  "ORBITAL CATALOG" uppercase + "FILTERED" badge
           bg-surface-container-highest text-on-surface-variant text-[11px]
    Right: 2 view-toggle icon buttons (grid_view / list)
           active one: bg-primary/20 border border-primary/40

  Table header row (grid grid-cols-7, px-4 py-3
    bg-surface-container/60 border-b border-outline-variant/20):
    Object/NORAD (col-span-2) | Type | Alt (km) | Inc (°) | Last Epoch | Status
    JetBrains Mono text-[11px] uppercase tracking-widest text-on-surface-variant

  5 data rows (each: grid grid-cols-7 px-4 py-3
    hover:bg-surface-container-highest/60 border-b border-outline-variant/10
    relative cursor-pointer):

    Left accent bar: absolute left-0 top-1/2 -translate-y-1/2
                     w-1 h-8 rounded-full [color varies by risk]

    Row 1: [lime bar]   STARLINK-3192 / 49381 | PAYLOAD | 540.2 | 53.2 | 2023-10-25
           Status: pulsing lime dot
    Row 2: [orange bar] FENGYUN 1C DEB / 30012 | DEBRIS | 490.5 | 98.6 | 2023-10-24
           Status: orange dot
    Row 3: [secondary]  SL-8 R/B / 15483 | ROCKET BODY | 580.1 | 82.9 | 2023-10-25
    Row 4: [lime bar]   ONEWEB-0231 / 48099 | PAYLOAD | 450.0 | 87.9 | 2023-10-25
    Row 5: [orange bar] NOAA 16 DEB / 41123 | DEBRIS | 510.3 | 99.1 | 2023-10-23

  Pagination footer (flex justify-between p-4
    border-t border-outline-variant/20 bg-surface-container/40):
    Left:  "Showing 1-5 of 1,482 objects" text-on-surface-variant text-[13px]
    Right: [< 1 2 3 ... >] — page 1 active: bg-primary/20 border-primary/40 text-primary
```

---

## SCREEN 03 — Phase 03: Orbit Propagation Monitor

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "Phase 03: Orbit Propagation Monitor"
ACTIVE NAV: Phase 03: Injection (hub icon)

SCANLINE EFFECT (global):
  Fixed div, full-screen, pointer-events-none, z-[9999], opacity-[0.3]
  background: repeating-linear-gradient(
    to bottom,
    rgba(255,255,255,0) 50%,
    rgba(0,0,0,0.1) 50%
  ) background-size: 100% 4px

BACKGROUND:
  body bg-[#131318]
  radial-gradient(circle at 50% 50%,
    rgba(22,27,34,0) 0%, rgba(14,14,19,0.9) 100%)
  grid overlay: rgba(122,122,255,0.03) lines, 100px spacing

HEADER STATUS BAR (flex justify-between items-end mb-6):
  Left:
    h2: "Orbit Propagation Monitor" Hanken Grotesk text-[28px]
    p:  "SGP4 Vectorization Protocol Active"
        JetBrains Mono text-on-surface-variant text-[13px]
  Right (flex gap-3):
    Pill 1: pulsing lime dot + "SYS ACTIVE"
            text-cyber-lime, glass-panel border-cyber-lime/30
    Pill 2: "EPOCH: 2024-11-20T08:45:00Z"
            text-surface-tint JetBrains Mono, glass-panel

MAIN GRID: grid grid-cols-1 md:grid-cols-12 gap-panel-gap flex-1 min-h-0

──────────────────────────────────────────
LEFT COLUMN — md:col-span-8
──────────────────────────────────────────

MAIN VIZ PANEL (glass-panel rounded-lg flex-1 relative overflow-hidden
  border border-outline-variant/30):

  Background layers (all absolute, pointer-events-none):
    Purple blob: -top-32 -left-32 w-64 h-64 bg-surface-tint/10 blur-3xl
    Orange blob: -bottom-32 -right-32 w-64 h-64 bg-tertiary/10 blur-3xl
    Grid overlay bg-surface-container-lowest/80
      (dual grid: 100px major rgba(193,193,255,0.1) +
                  20px minor rgba(193,193,255,0.05))
    3 wireframe arcs: border-radius 50%, dashed tertiary/20,
      nested at 150%/120%/80% of panel size

  Panel header (p-4 border-b bg-surface-container/60 backdrop-blur-md z-10):
    Left:  grid_view icon + "7-Day Propagation Matrix" text-surface-tint
    Right: "Δt: 60s" dark pill (JetBrains Mono text-[12px])
           + "VIZ ACTIVE" pill text-primary border-primary/50
             3d_rotation icon

  CHART AREA (flex-1 relative z-10 p-6 flex flex-col justify-end):

    Y-axis ticks (absolute left-6 top-6 bottom-16,
      flex flex-col justify-between border-r border-outline-variant/30 pr-2):
      1.0 / 0.8 / 0.6 / 0.4 / 0.2 / 0.0
      JetBrains Mono text-[10px] text-outline-variant

    SVG (absolute inset-0, preserveAspectRatio="none", viewBox="0 0 1000 400"):
      <defs>
        <linearGradient id="lineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%"  stop-color="#c1c1ff" stop-opacity="0.8"/>
          <stop offset="100%" stop-color="#ccff00" stop-opacity="0.8"/>
        </linearGradient>
        <linearGradient id="fillGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"  stop-color="#c1c1ff" stop-opacity="0.3"/>
          <stop offset="100%" stop-color="#c1c1ff" stop-opacity="0"/>
        </linearGradient>
      </defs>
      Fill path: M0,350 Q100,300 200,250 T400,150 T600,200 T800,100 T1000,50
                 L1000,400 L0,400 Z — fill: url(#fillGrad)
      Main line: same curve, no fill
                 stroke: url(#lineGrad), strokeWidth=3
                 stroke-dasharray: 1000, stroke-dashoffset: 1000
                 animation: dash 5s linear infinite
      Secondary dashed line: slightly different curve
                 stroke: #ffb86a, strokeWidth=2
                 stroke-dasharray: "8,4"
      Reference horizontal: y=200, x1=0 x2=1000
                 stroke: #ccff00, stroke-dasharray: "4,4"
      @keyframes dash { to { stroke-dashoffset: 0; } }

    4 pulsing data-point dots (absolute positioned, bg-surface-tint,
      w-2 h-2 rounded-full, box-shadow glow)
    1 terminal dot at right end (bg-cyber-lime, w-3 h-3, larger glow)

    CROSSHAIR (at ~60% horizontal):
      Vertical line: absolute left-[60%] top-6 bottom-12
                     w-px bg-outline-variant/50
      Tooltip (bg-surface-container-highest/90 border-outline-variant/50
        p-2 rounded text-[10px] JetBrains Mono):
        "DEV: +0.023" text-surface-tint font-bold
        "T+86h 14m"   text-outline

    X-axis labels (absolute bottom-4 left-16 right-6 flex justify-between):
      T+0 / T+24h / T+48h / T+72h / T+96h / T+120h / T+144h / T+168h
      JetBrains Mono text-[10px] text-outline-variant

BOTTOM ROW (grid grid-cols-2 gap-panel-gap h-40):

  Panel A — VECTOR GENERATION:
    glass-panel p-5
    border-t border-t-tertiary/50
    bg-gradient-to-b from-surface-container/80 to-surface-container-low/80

    Header: memory icon text-tertiary + "Vector Generation"
    2 progress bars:
      BATCH 01 [LEO] — 84%:
        Label row + percentage right-aligned
        Bar: bg-surface-container-highest h-2 rounded-full
        Fill: bg-gradient-to-r from-tertiary-container to-tertiary w-[84%]
              animate-pulse shimmer overlay
      BATCH 02 [MEO] — 42%:
        Fill: bg-gradient-to-r from-primary-container/50 to-primary w-[42%]

  Panel B — MEMORY DIAGNOSTICS:
    glass-panel p-5
    border-t border-t-secondary/50

    Header: storage icon text-secondary + "Memory Diagnostics"
    Centered flex row with vertical divider:
      "4.2 GB" Hanken Grotesk text-[32px] text-secondary font-bold
      label: "Float32 Cache" text-[11px] text-on-surface-variant
      vertical divider: w-px h-12 bg-outline-variant/20
      "1.8 M"  Hanken Grotesk text-[32px] text-on-surface font-bold
      label: "States/Sec"

──────────────────────────────────────────
RIGHT COLUMN — md:col-span-4
──────────────────────────────────────────

VALIDATION PANEL (glass-panel rounded-lg flex-1
  border-l-4 border-l-surface-tint overflow-hidden):

  Header: fact_check icon text-primary + "Vallado Validation"
          + "PASSING" badge text-primary bg-primary/10 border-primary/20

  2 metric rows:
    Position Error (Max):
      Value: "< 10⁻⁶ km" text-cyber-lime JetBrains Mono font-bold
      Progress bar 5% filled cyber-lime
    Velocity Error (Max):
      Value: "< 10⁻⁹ km/s" text-cyber-lime
      Progress bar 2% filled cyber-lime

  Mini table (JetBrains Mono text-[11px]):
    Headers: Catalog ID / Δ Pos (m) / Status
    25544  |  0.0004  |  OK   (text-cyber-lime)
    48274  |  0.0012  |  OK
    39227  |  0.0450  |  WARN (text-tertiary)
    43013  |  0.0001  |  OK

PARAMETERS PANEL (glass-panel rounded-lg p-4
  border-l-4 border-l-outline):

  Header: "Propagation Parameters" text-surface-tint font-bold
  2-col grid:
    Time Step (s):   input value "60"
    Duration (days): input value "7"
    Both: bg-surface-container border-outline-variant
          focus:border-cyber-lime JetBrains Mono
  Button "Recalculate Vectors" with refresh icon:
    border-surface-tint text-surface-tint
    hover:bg-surface-tint/10
```

---

## SCREEN 04 — Phase 04: Conjunction Detection Engine

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "Conjunction Detection Engine — MC-01 OPS"
ACTIVE NAV: Phase 04: Deployment (space_dashboard icon)

TOPBAR extras (right side, before icon buttons):
  Nav tabs (hidden lg:flex gap-0 border-b-2 border-transparent):
    "OVERVIEW"         — text-on-surface-variant px-4 py-1
    "DETECTION ENGINE" — text-cyber-lime border-b-2 border-cyber-lime (ACTIVE)
    "MANEUVER PLANNING" — text-on-surface-variant px-4 py-1

BACKGROUND:
  bg-deep-slate (#161b22)
  radial scrim: transparent 30% → rgba(14,14,19,0.85) 100%
  grid overlay: rgba(145,143,160,0.2) lines 100px, opacity 5%

SUB-HEADER (flex justify-between items-end mb-6):
  Left:
    Badge: "ENGINE STATUS: NOMINAL" text-tertiary border-tertiary/30
           + "EPOCH: 2024-11-20T08:45:00Z" text-on-surface-variant
    h2: "Conjunction Detection Engine" Hanken Grotesk text-[28px]
    p:  "Broad-phase cKDTree intersection algorithms active.
         Monitoring complete LEO catalog."
  Right: "RE-RUN PASS" button with refresh icon
         bg-surface-container-high border-outline-variant

TOP METRICS ROW (grid grid-cols-4 gap-panel-gap mb-6):

  CARD 1 — INITIAL SPACE PAIRINGS (hero card):
    bg-[#1a1a2e] border border-primary/40 rounded-xl p-6 relative overflow-hidden
    box-shadow: 0 0 30px rgba(193,193,255,0.1)
    Purple glow blob: absolute -right-8 -top-8 w-32 h-32
                      bg-primary/20 blur-3xl
    Label: "Initial Space Pairings"
           JetBrains Mono text-[11px] text-surface-tint uppercase tracking-widest
    Icon:  public icon text-primary animate-pulse text-[24px] mt-1
    Value: "11.3B" Hanken Grotesk text-[40px] font-bold text-white
           drop-shadow: 0 0 20px rgba(193,193,255,0.6)
    Sub:   timer icon + "Time to compute: 42ms" text-cyber-lime font-bold
    Bottom bar: absolute bottom-0 left-0 right-0 h-[3px]
                bg-primary glow shadow

  CARD 2 — AABB PRUNING:
    glass-panel border-[#7a7aff] rounded-xl p-6
    Label: "AABB Pruning" + filter_alt icon text-outline
    Value: "2.4M" Hanken Grotesk text-[32px]
    Sub:   "↓ 99.97% Reduction" text-cyber-lime font-bold
    Progress bar 40% filled cyber-lime

  CARD 3 — CKDTREE QUERIES:
    Label: "cKDTree Queries" + account_tree icon text-outline
    Value: "842" text-solar-orange Hanken Grotesk text-[32px]
    Sub:   "Volume Intersects (r < 50km)" text-on-surface-variant
    Progress bar 80% filled solar-orange

  CARD 4 — HARD CANDIDATES:
    glass-panel border-l-4 border-l-pulsar-red rounded-xl p-6
    shadow: 0 0 15px rgba(255,51,51,0.1)
    Label: "Hard Candidates" text-pulsar-red font-bold
           + crisis_alert icon animate-pulse text-pulsar-red
    Value: "12" text-pulsar-red Hanken Grotesk text-[40px]
    Sub:   "Requires CPA Refinement" text-on-surface-variant

MAIN DATA AREA (grid grid-cols-1 lg:grid-cols-3 gap-panel-gap):

──────────────────────────────────────────
LEFT — CPA REFINEMENT PIPELINE
(lg:col-span-1, glass-panel rounded-lg p-6)
──────────────────────────────────────────
  Header: sync icon animate-spin text-primary
          + "CPA Refinement Pipeline" text-surface-tint font-bold

  4-step vertical timeline:
    Between steps: w-px h-10 connector line from icon center

    STEP 1 (COMPLETE — cyber-lime):
      Row: circle w-10 h-10 bg-cyber-lime/10 border border-cyber-lime/30
           relative — ping animation: absolute inset-0 rounded-full
           bg-cyber-lime/20 animate-ping
           model_training icon text-cyber-lime inside
      Right:
        Title: "SGP4 Propagation"
               JetBrains Mono font-bold text-on-surface
        Desc:  "Advanced drag models applied to top 842 candidates."
               text-on-surface-variant text-[13px]

    STEP 2 (COMPLETE):
      network_node icon, cyber-lime, Title: "Covariance Scaling"
      Desc: "Mahalanobis distance thresholding. Hard body radius 15m."

    STEP 3 (IN PROGRESS — solar-orange):
      calculate icon animate-pulse text-solar-orange
      Title: "CPA Calculation" text-solar-orange
      Live indicator: pulsing dot + "IN PROGRESS" text-solar-orange text-[10px]
      Desc: "Brent's method optimization running on remaining 12 pairs."
      Progress bar: 65% filled solar-orange
                    white shimmer overlay animation

    STEP 4 (PENDING — dim):
      analytics icon text-outline-variant, opacity-50
      Title: "PoC Assessment" text-on-surface-variant
      Desc:  "Probability of Collision integration over 2D encounter plane."

──────────────────────────────────────────
RIGHT — HIGH-RISK CONJUNCTION EVENTS
(lg:col-span-2, glass-panel bg-[#e8e8ff05]
border-[#7a7aff] rounded-lg overflow-hidden)
──────────────────────────────────────────
  Header (p-4 border-b border-outline-variant/20 flex justify-between):
    Left:  list_alt icon text-primary + "High-Risk Conjunction Events"
    Right: "Sorted by Miss Distance (Asc)" text-on-surface-variant text-[12px]

  Table (w-full, overflow-x-auto):
    Headers: Impact | Sec. Object ID | TCA (UTC) | Miss Dist (km)
             | Rel Vel (km/s) | Action
    JetBrains Mono text-[11px] uppercase tracking-widest
    bg-surface-container/40 border-b border-outline-variant/20

  ROW 1 (HIGH RISK — pulsar-red):
    bg-pulsar-red/5, relative
    Left stripe: absolute left-0 top-0 bottom-0 w-1
                 bg-pulsar-red box-shadow: 0 0 8px #ff3333
    Impact:  warning icon animate-pulse text-pulsar-red
    Object:  "NORAD 43219" font-bold text-pulsar-red
             "IRIDIUM 33 DEB" text-on-surface-variant text-[12px]
    TCA:     T+04:12:33
    Miss:    "0.142" text-pulsar-red font-bold
    Vel:     14.28
    Action:  "Analyze" button — bg-pulsar-red/20 border-pulsar-red
              text-pulsar-red hover:bg-pulsar-red hover:text-white
              glow shadow, btn-tactile style

  ROW 2 (MEDIUM — solar-orange):
    error_outline icon | NORAD 88321 / UNKNOWN DEB
    T+08:45:11 | 1.855 text-solar-orange | 11.05
    "Analyze" border-solar-orange/50 text-solar-orange

  ROW 3 (MEDIUM):
    NORAD 25544 / ISS (ZARYA) | T+11:02:59 | 3.201 text-solar-orange | 7.66

  ROW 4 (LOW — cyber-lime):
    info icon text-cyber-lime/70 | NORAD 55123 / STARLINK-3321
    T+15:30:00 | 8.440 | 12.90
    "View" button — border-outline-variant text-outline

  ROW 5 (LOW):
    NORAD 12345 / COSMOS 2251 DEB | T+21:14:45 | 12.105 | 15.11
    "View" button

  All rows: hover:bg-[color]/5, divide-y divide-outline-variant/20
  btn-tactile: box-shadow 0 2px 0 rgba(0,0,0,0.5); :active translateY(2px)
```

---

## SCREEN 05 — Phase 05: ML Collision Risk Prediction

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "ML Collision Risk Prediction"
ACTIVE NAV: Phase 05: Station-Keep (radar icon)

BACKGROUND:
  bg-surface
  fixed radial-gradient from transparent 30% → surface-container-lowest
  fixed grid overlay: surface-tint lines, 100px, opacity 5%

GLOBAL HERO METRICS ROW
(flex justify-between border-b border-outline-variant/30 pb-6 mb-8):
  Left:
    h1: "ML Collision Risk Prediction" Hanken Grotesk text-[32px]
    Row: pulsing lime dot + "Model: v4.2.1-beta | Run: T-00:00:15"
         JetBrains Mono text-[12px] text-on-surface-variant uppercase
  Right (flex items-center gap-8):
    Stat 1:
      Label: "Spearman" text-on-surface-variant text-[11px]
      Value: "0.892" JetBrains Mono text-[28px] text-cyber-lime font-bold
    Vertical divider: w-px h-12 bg-outline-variant/30
    Stat 2:
      Label: "AUC@1e-4"
      Value: "0.994" text-primary JetBrains Mono text-[28px]

MAIN BENTO GRID (grid grid-cols-1 lg:grid-cols-12 gap-8):

──────────────────────────────────────────
HERO EVENT PANEL — lg:col-span-8
──────────────────────────────────────────
  Style: hero-glow =
    background: linear-gradient(135deg, rgba(255,51,51,0.05), rgba(27,27,32,0.9))
    border: 1px solid rgba(255,51,51,0.3)
    box-shadow: 0 0 30px rgba(255,51,51,0.15)
  Left stripe: absolute left-0 top-0 bottom-0 w-1.5 bg-pulsar-red
               box-shadow: 0 0 10px #ff3333

  Header (flex justify-between items-start mb-6):
    Left:
      Badges row:
        "Critical Risk" badge: warning icon bg-pulsar-red/20
          border-pulsar-red text-pulsar-red text-[11px]
        "RANK #1" badge: border-pulsar-red/30 bg-pulsar-red/5 text-pulsar-red
      h2 (mt-2): "IRIDIUM 33" font-bold
              + " vs " text-outline-variant font-normal
              + "COSMOS 2251"
              Hanken Grotesk text-[32px]
    Right: stat box
      bg-surface-container-low/50 border border-pulsar-red/20 p-4 rounded-lg
      Label: "Risk Score" text-on-surface-variant uppercase text-[11px]
      Value: "99.8%" Hanken Grotesk text-[40px] text-pulsar-red font-bold
             drop-shadow: 0 0 20px rgba(255,51,51,0.5)

  4-col metrics grid (grid grid-cols-4 gap-4 mb-6):
    Each cell: bg-surface-container p-4 rounded-lg
               border border-outline-variant/20
               hover:border-outline-variant/50 text-center
    Probability (Pc): 1.2e-2
    TCA (UTC):        16:55:00
    Miss Distance:    12.4m
    Rel Velocity:     14.7 km/s
    Labels: JetBrains Mono text-[10px] text-on-surface-variant uppercase
    Values: JetBrains Mono text-[18px] text-on-surface font-bold

  SHAP ATTRIBUTION (border-t border-outline-variant/20 pt-6):
    Header: analytics icon text-primary
            + "SHAP Attribution Analysis" text-on-surface-variant uppercase
    Sub:    "Impact on Prediction" text-[11px] text-outline-variant (right)

    3 bar rows (space-y-4):
      Each: flex items-center gap-4

      Feature name (w-1/4 text-right JetBrains Mono text-[13px]
                    text-on-surface-variant truncate)
      Bar track (flex-1 h-3 bg-surface-container rounded-full
                 border border-outline-variant/10 relative overflow-hidden):
        Center divider: absolute left-1/2 w-px h-full bg-on-surface/30
        Fill — starts at center:
          LEFT fill = negative feature (extends leftward from center)
          RIGHT fill = positive feature (extends rightward from center)
      Value (w-20 text-right JetBrains Mono font-bold tabular-nums)

      Row 1: miss_distance | LEFT bar 41% bg-gradient(pulsar-red→transparent)
             | "-0.410" text-pulsar-red
      Row 2: c_dot_r       | LEFT bar 28% same gradient
             | "-0.280" text-pulsar-red
      Row 3: obs_time_diff | RIGHT bar 15% bg-gradient(primary→transparent)
             | "+0.150" text-primary

──────────────────────────────────────────
RANKED ANOMALIES — lg:col-span-4
──────────────────────────────────────────
  Header (flex justify-between items-center mb-4):
    "Ranked Anomalies" Hanken Grotesk text-[20px]
    "View All" link text-primary hover:text-cyber-lime text-[13px]

  4 rank cards (space-y-3, max-h-[700px] overflow-y-auto):

    RANK 2 (solar-orange, border-l-4 border-l-solar-orange):
      glass-panel p-5 hover:bg-surface-container-highest cursor-pointer group
      bg-gradient-to-r from-solar-orange/5 to-transparent (right side)
      Header row: "RANK #2" badge bg-solar-orange/10 text-solar-orange
                  + Pc: "8.4e-4" text-on-surface-variant (right)
      Title: "STARLINK-1432 vs DEBRIS" group-hover:text-solar-orange
      2-col grid border-t pt-3:
        Score: 84.2% | Miss Dist: 185m

    RANK 3 (solar-orange): ONEWEB-024 vs NOAA-17 DEB
      Pc: 5.1e-4 | Score: 76.5% | Miss: 240m

    RANK 4 (tertiary, border-l-tertiary): ISS vs FENGYUN-1C DEB
      Pc: 1.2e-5 | Score: 62.1% | Miss: 890m

    RANK 5 (primary, border-l-primary, opacity-80):
      ENVISAT vs COSMOS 1408 DEB
      Pc: 8.0e-6 | Score: 45.8% | Miss: 1.2km
```

---

## SCREEN 06 — Phase 06: Agentic Maneuver Planner

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "AGENTIC MANEUVER PLANNER"
ACTIVE NAV: Phase 06: Conjunction (cognition icon)

CUSTOM CSS:
  .glass-panel {
    background: rgba(232,232,255,0.05);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(122,122,255,0.3);
  }
  .glow-red  { box-shadow: 0 0 15px rgba(255,51,51,0.4); }
  .glow-lime { box-shadow: 0 0 15px rgba(204,255,0,0.3); }
  .safety-stripes {
    background: repeating-linear-gradient(
      45deg,
      rgba(193,193,255,0.1) 0px,
      rgba(193,193,255,0.1) 10px,
      transparent 10px,
      transparent 20px
    );
  }
  @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }
  .cursor-blink { animation: blink 1s step-end infinite; }

BACKGROUND:
  Earth from space photo (use Unsplash or deep-space placeholder)
  Scrim overlay: radial-gradient(ellipse at center,
    transparent 30%, #0e0e13 100%)
  Tactical grid: rgba(145,143,160,0.05) lines, 100px

PAGE HEADER (flex justify-between items-end mb-4):
  Left:
    h1: "AGENTIC MANEUVER PLANNER"
        Hanken Grotesk text-[28px]
    p:  "CDA EVENT ID: #X-9982-ALPHA | TARGET: OBS-1"
        JetBrains Mono text-on-surface-variant
  Right: "HIGH RISK DETECTED" banner
    bg-pulsar-red text-surface-container-lowest
    JetBrains Mono text-[11px] font-bold px-4 py-2
    animate-pulse, glow-red
    crisis_alert icon mr-2

MAIN GRID: grid grid-cols-1 lg:grid-cols-12 gap-6 flex-1

──────────────────────────────────────────
LEFT COLUMN — lg:col-span-4
──────────────────────────────────────────

DECISION PANEL:
  glass-panel rounded-lg p-5
  border-l-4 border-l-pulsar-red
  bg-surface-container-lowest/40

  Title: "RECOMMENDED ACTION"
    JetBrains Mono text-[11px] uppercase tracking-widest text-surface-tint
    border-b border-outline-variant/30 pb-3 mb-4

  3-button row (grid grid-cols-3 gap-2):
    MONITOR:  border-outline-variant text-on-surface-variant
              hover:bg-surface-container-high
    MANEUVER: border-pulsar-red bg-pulsar-red/20 text-pulsar-red glow-red
              font-bold (SELECTED STATE)
    ESCALATE: border-solar-orange text-solar-orange
              hover:bg-solar-orange/10
    All: JetBrains Mono text-[11px] uppercase tracking-widest
         px-3 py-2 rounded border

  AGENT RATIONALE (mt-5):
    Header (flex items-center gap-2 mb-2):
      smart_toy icon text-surface-tint
      "Agent Rationale" text-[10px] uppercase tracking-widest
      3 pulsing dots (w-1.5 h-1.5 bg-cyber-lime rounded-full,
                      animate-bounce stagger 0ms/150ms/300ms)
      "PROCESSING" text-cyber-lime text-[10px]

    Terminal text area:
      bg-[#0a0a0e] border border-outline-variant/50
      rounded-lg p-4 font-mono text-[13px]
      overflow-y-auto min-h-[180px] space-y-1

      "CRITICAL:" in text-pulsar-red font-bold
      "Pc has breached the 1e-4 threshold.
       Secondary object (DEB-442) cross-track
       error margin decreasing rapidly."
       text-on-surface

      empty line

      "> Generating evasive vector..."
        text-cyber-lime opacity-80
      "> Rescreening post-burn trajectory..."
        text-cyber-lime opacity-80
      "> Clearance confirmed."
        text-cyber-lime
        + blinking cursor block:
          inline-block w-2 h-4 bg-cyber-lime
          animate-[blink_1s_step-end_infinite]

  EXECUTE BURN SEQUENCE button (mt-5 w-full group):
    bg-[#16161c] border-2 border-surface-tint/60
    text-surface-tint py-4 px-5
    hover:bg-surface-tint hover:text-[#111]
    transition-all duration-200
    flex items-center justify-between
    position relative overflow-hidden

    Safety stripes overlay (absolute inset-0 opacity-5
      group-hover:opacity-10 safety-stripes transition)

    Left:  lock_open icon bg-surface-tint/20 p-1.5 rounded-sm
    Text:  "EXECUTE BURN SEQUENCE"
           JetBrains Mono font-bold tracking-[0.2em] text-[12px]
    Right: arrow_forward_ios icon

──────────────────────────────────────────
RIGHT COLUMN — lg:col-span-8
──────────────────────────────────────────

BURN COMPUTE PANEL:
  glass-panel rounded-lg p-5
  bg-surface-container-lowest/60 backdrop-blur-xl

  Header (flex justify-between items-center mb-5):
    Left:  calculate icon text-surface-tint
           + "AVOIDANCE BURN COMPUTE" JetBrains Mono uppercase
    Right: "NOMINAL" badge — pulsing lime dot
           text-cyber-lime bg-cyber-lime/10 border-cyber-lime/30

  3-column data grid (grid grid-cols-3 gap-4):
    Each cell: bg-[#0e0e13] border border-outline-variant/20
               rounded-lg p-5 text-center relative overflow-hidden
    Top gradient line: absolute top-0 left-0 right-0 h-[2px]
      bg-gradient-to-r from-transparent via-surface-tint/50 to-transparent

    Cell 1: label "Delta-V Required" text-[11px] text-on-surface-variant
            value "0.45" Hanken Grotesk text-[40px] text-white font-bold
            unit "m/s" text-on-surface-variant text-[13px]

    Cell 2: label "Burn Direction"
            value "+Anti-Track" Hanken Grotesk text-[24px]

    Cell 3: label "TCA Offset"
            value "-12.5" Hanken Grotesk text-[40px]
            unit "sec"

BEFORE/AFTER COMPARISON (grid grid-cols-2 gap-6 flex-1 mt-6):

  PRE-MANEUVER:
    glass-panel p-6 border-l-4 border-l-pulsar-red
    bg-[#110505]/40 relative overflow-hidden
    Glow blob: absolute right-0 top-0 w-32 h-32
               bg-pulsar-red/5 blur-3xl
    Title: warning icon + "PRE-MANEUVER PREDICTION"
           text-pulsar-red uppercase tracking-[0.2em] text-[11px]
    3 data rows (border-b border-pulsar-red/20 py-3 flex justify-between):
      Miss Distance:  "0.8 km"    text-pulsar-red text-[20px] font-bold
      Pc:             "3.2e-4"    text-pulsar-red
      Radial Clear.:  "150 m"

  POST-MANEUVER (estimated):
    glass-panel p-6 border-l-4 border-l-cyber-lime
    bg-[#051105]/40 relative overflow-hidden
    Glow blob: bg-cyber-lime/5 blur-3xl
    Title row: check_circle icon + "POST-MANEUVER (EST.)"
               text-cyber-lime + refresh icon button (right)
    3 data rows (border-b border-cyber-lime/20 py-3):
      Miss Distance:  "14.2 km" text-cyber-lime text-[24px] font-bold
                      sub-label: "+13.4 km gain" text-cyber-lime/70 text-[11px]
      Pc:             "1.1e-7" text-cyber-lime
                      sub: "Safe threshold"
      Radial Clear.:  "2.4 km"
```

---

## SCREEN 07 — Phase 07: Backend Real-Time Monitor

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "Flask/Socket.IO Server Status"
ACTIVE NAV: Phase 07: Avoidance (warning icon, FILL=1)
  SideNav System Logs footer: ACTIVE style
    (bg-surface-container-highest/40 border-primary/20 text-primary)

BACKGROUND:
  bg-deep-slate (#161b22)
  Fixed star field (tiny white dots at varied positions)
  Radial scrim: transparent center → rgba(22,27,34,0.9)
  bg-gradient-to-t from-deep-slate/80 via-transparent to-deep-slate/50

SUB-HEADER (flex justify-between items-end mb-4):
  Left:
    label: router icon + "Backend & Real-Time Monitor"
           JetBrains Mono text-[11px] uppercase tracking-widest text-surface-tint
    h2: "Flask/Socket.IO Server Status" Hanken Grotesk text-[24px]
  Right: status pill — pulsing lime dot + "SYS: ONLINE"
    text-cyber-lime bg-surface-container-high/80 border-cyber-lime/30
    box-shadow: 0 0 10px rgba(204,255,0,0.2)

MAIN GRID: grid grid-cols-12 gap-panel-gap flex-1 min-h-0

──────────────────────────────────────────
LEFT COLUMN — col-span-12 xl:col-span-4
──────────────────────────────────────────

TRAFFIC METRICS:
  glass-panel rounded-xl p-5

  Header: monitoring icon text-primary + "Traffic Metrics" uppercase

  2-col stat grid (grid grid-cols-2 gap-3 mt-4):
    Stat 1 — Active Conns:
      bg-surface-container-lowest/80 border-l-4 border-l-cyber-lime
      rounded-lg p-3
      "1,024" Hanken Grotesk text-[28px] font-bold text-on-surface
      "↑ +12%" text-cyber-lime text-[12px]
      label: "Active Conns" text-on-surface-variant text-[11px]
    Stat 2 — Msg Rate:
      "482" + "→ Stable" text-on-surface-variant

  BAR CHART (min-h-[140px] bg-surface-container-lowest/60
    border border-outline-variant/30 rounded-lg p-2 mt-4 relative):
    Y-axis: 0/1k/2k/3k/4k (top, JetBrains Mono text-[9px])
    12 bars (flex items-end h-full gap-1):
      Each: w-full rounded-t bg-primary/[varied opacity]
      Heights vary randomly 30–100%
      LAST BAR: bg-cyber-lime/80 box-shadow: 0 0 8px rgba(204,255,0,0.5)
      All bars: @keyframes bar-pulse { 0%,100%{height:X%} 50%{height:X+10%} }
                animation staggered by index × 200ms, 3s infinite alternate
    X-axis labels: T-60s / T-30s / NOW (text-[9px] text-outline-variant)

REST API CATALOG:
  glass-panel rounded-xl p-5 flex-1

  Header (flex justify-between):
    api icon text-primary + "REST API Catalog" uppercase
    REFRESH button with refresh icon: border-outline-variant text-outline

  4 endpoint cards (space-y-3):
    Each: bg-surface-container-lowest/80 border border-outline-variant/30
          p-3 rounded-lg hover transition

    GET /api/catalog (hover:border-cyber-lime/50):
      Method badge: "GET" bg-cyber-lime/10 text-cyber-lime
                    border border-cyber-lime/30 JetBrains Mono text-[10px]
      Path:   "/api/catalog" group-hover:text-cyber-lime
      Time:   "200ms" text-on-surface-variant (right)
      Desc:   "Retrieve full active orbital catalog including TLE data."
              text-on-surface-variant text-[12px] mt-1

    GET /api/events (SSE):
      Time: "SSE" | Desc: "Stream conjunction events (SSE) TCA < 24h."

    POST /api/maneuver/calc (hover:border-solar-orange/50):
      Badge: "POST" bg-solar-orange/10 text-solar-orange border-solar-orange/30
      Time: "850ms" | Desc: "Evasive maneuver vectors. Needs target_id, dV_max."

    DEL /api/session/clear (hover:border-pulsar-red/50):
      Badge: "DEL" bg-pulsar-red/10 text-pulsar-red
      Time: "45ms" | Desc: "Clear temporary trajectory caches."

──────────────────────────────────────────
RIGHT COLUMN — col-span-12 xl:col-span-8
(glass-panel rounded-xl flex flex-col
border-outline-variant/30 shadow relative overflow-hidden)
──────────────────────────────────────────

TERMINAL HEADER:
  bg-surface-container-lowest/90 border-b border-outline-variant/30
  px-4 py-3 flex items-center justify-between
  Left:
    3 window dots (w-3 h-3 rounded-full bg-surface-variant each)
    terminal icon text-surface-tint ml-3
    "syslog@orbital-core:~" JetBrains Mono font-bold text-surface-tint
  Right:
    "LIVE: SOCKET.IO" badge — pulsing dot text-cyber-lime
                              bg-cyber-lime/10 border-cyber-lime/30
    Divider
    3 icon buttons: filter_alt | download | fullscreen
      text-on-surface-variant hover:text-white
      bg-surface-container-high rounded border-transparent

LOG CANVAS (flex-1 bg-[#0d1117] p-5
  overflow-y-auto JetBrains Mono text-[13px] leading-relaxed space-y-1.5):

  Scanline pseudo-overlay (absolute inset-0 pointer-events-none
    opacity-[0.03] repeating-linear-gradient dark lines)

  Color classes:
    .ts   { color: #918fa0; opacity: 0.8; }           ← timestamps
    .info { color: #c1c1ff; font-weight: bold; }
    .warn { color: #ff8c00; font-weight: bold; }
    .crit { color: #ff3333; font-weight: bold;
            text-shadow: 0 0 8px rgba(255,51,51,0.6); }
    .ok   { color: #ccff00; font-weight: bold; }

  Log rows (each: flex gap-4 hover:bg-white/[0.02] px-2 py-1 rounded):

    14:02:41.002 [INFO] clock sync: ntp.stfc.ac.uk offset +0.002ms
    14:02:45.118 [INFO] socket connected: client_id x8f9a2b
    14:03:12.440 [WARN] recommendation: maneuver prep advised for NORAD 44291
      ← row bg-solar-orange/5, border-l-2 border-l-solar-orange/50
    14:03:15.892 [INFO] telemetry update: 1,402 objects in 42ms
    14:03:30.001 [INFO] clock sync offset -0.001ms
    14:03:42.991 [CRIT] conjunction_alert: TCA<120s. SAT-ALPHA vs DEBRIS-88X. PoC:0.0824
      ← bg-pulsar-red/10, border-l-2 border-l-pulsar-red/50, animate-pulse
    14:03:43.050 [INFO] api request: POST /api/maneuver/calc from x8f9a2b
    14:03:43.880 [OK]   api response: 200 OK. Vector: dV 0.4 m/s radial
    14:03:52.114 [CRIT] collision_warning: IRIDIUM 33 vs COSMOS 2251.
                         TCA<300s. Miss:0.142km. PoC:0.998. Emergency protocol.
      ← FULL HIGHLIGHT: bg-pulsar-red/20 border border-pulsar-red/50
         box-shadow: 0 0 10px rgba(255,51,51,0.2)
         safety-stripes overlay, animate-pulse

    Cursor line: "root@sys:~#" text-cyber-lime
                 + blinking block cursor (border-r-2 border-cyber-lime animate-[blink])

TERMINAL INPUT FOOTER:
  bg-[#0a0d14] p-3 border-t border-outline-variant/20
  flex items-center gap-3
  ">" text-cyber-lime font-bold
  Input: flex-1 bg-transparent text-cyber-lime JetBrains Mono
         caret-color: #ccff00
         placeholder: "Enter system command, grep pattern, or filter query..."
  "Ctrl+C to cancel" micro-badge:
    border border-outline-variant/30 px-1.5 py-0.5
    text-outline-variant text-[10px]
```

---

## SCREEN 08 — Phase 08: Collision Impact View Simulation

```
BUILD: Full-screen dark aerospace dashboard — HUD OVERLAY STYLE.
TITLE: "Phase 08: Monitoring — Collision Impact View"
ACTIVE NAV: Phase 08: Monitoring (query_stats icon, FILL=1)
Full viewport: h-screen overflow-hidden
TOPBAR right: add UTC live clock (id="utc-clock") JetBrains Mono text-[13px]
  setInterval(() => {
    document.getElementById('utc-clock').textContent =
      new Date().toUTCString().replace('GMT','UTC');
  }, 1000);

BACKGROUND LAYERS (z-index order):
  z-[-2]: fixed bg-[#131318]
  z-[-1]: fixed deep-space photo (mix-blend-screen opacity-30)
  z-0:    fixed grid-overlay rgba(145,143,160,0.05) 100px
  z-0:    fixed bg-gradient-to-t from-deep-slate/80 via-transparent

CENTER RETICLE (absolute top-1/2 left-1/2
  -translate-x-1/2 -translate-y-1/2
  pointer-events-none hidden md:block w-[400px] h-[400px]):

  Outer glow div (absolute inset-0):
    background: radial-gradient(circle, rgba(255,51,51,0.2), transparent 60%)
    animation: pulse 2s infinite

  SVG 400×400 viewBox="0 0 400 400":
    Dashed orbit ring: cx=200 cy=200 r=150
      stroke=#918fa0 stroke-dasharray="2 6" opacity=0.4
    4 crosshair lines stroke=#ff3333 strokeWidth=1:
      top:    x1=200 y1=0   x2=200 y2=40
      bottom: x1=200 y1=360 x2=200 y2=400
      left:   x1=0   y1=200 x2=40  y2=200
      right:  x1=360 y1=200 x2=400 y2=200
    Center dot: cx=200 cy=200 r=3 fill=white animate-pulse
    Inner red glow ring: cx=200 cy=200 r=40
      fill=#ff3333 opacity=0.2 animate-pulse
    Impact burst: 8-pointed star at 200,200
      fill=#ff3333 opacity=0.8
    15 debris particles (random x 130–280, random y 130–280):
      6 in fill=#ffb86a r=1.5, 9 in fill=#c1c1ff r=1
    2 dashed trajectory lines from center:
      stroke=#ff3333 stroke-dasharray="2 2" opacity=0.5

MAIN GRID: grid grid-cols-1 md:grid-cols-12
  gap-panel-gap h-full relative z-10

──────────────────────────────────────────
LEFT HUD — md:col-span-3
──────────────────────────────────────────

PROPAGATION ENGINE:
  glass-panel rounded-lg p-4 pointer-events-auto
  border-l-4 border-l-cyber-lime relative
  Left stripe: absolute left-0 top-0 bottom-0 w-1 bg-cyber-lime

  Header: "Propagation Engine" JetBrains Mono uppercase
          + "Online" badge text-cyber-lime
  Data rows (JetBrains Mono text-[13px] space-y-2):
    Model:        SGP4/SDP4          text-primary
    Epoch Age:    0.42 days          text-primary
    Catalog Size: 24,591 obj         text-primary
    divider
    "SATELLITE.JS PROPAGATION ACTIVE"
    text-cyber-lime animate-pulse text-[11px] uppercase

CONJUNCTION TARGET:
  glass-panel rounded-lg p-4 pointer-events-auto flex-1
  border border-pulsar-red/30 relative overflow-hidden

  Left stripe: absolute left-0 top-0 bottom-0 w-1 bg-pulsar-red
    + pulse ring: absolute -left-1 top-1/2 w-4 h-4
      border-2 border-pulsar-red rounded-full animate-ping opacity-50

  Title: warning icon text-pulsar-red
         + "COLLISION DETECTED"
         Hanken Grotesk text-[18px] text-pulsar-red animate-pulse

  "Primary Asset" label (text-[10px] text-on-surface-variant uppercase)
  "NORAD 24946 (IRIDIUM 33)"
    JetBrains Mono text-[15px] text-primary font-bold
    border-b border-outline-variant/20 pb-2 mb-3

  "Secondary Object" label
  "NORAD 22675 (COSMOS 2251)"
    text-solar-orange font-bold

  Stats box (bg-surface-container-highest/50
    border border-pulsar-red/20 p-3 rounded mt-4 space-y-2):
    TCA:          "00:00:00 (IMPACT)"  text-pulsar-red font-bold .glitch-text
    Miss Dist:    "0.00 m"             text-primary
    Pc:           "1.0 (100%)"         text-pulsar-red font-bold
    Rel Velocity: "14.7 km/s"          text-primary

  .glitch-text CSS:
    @keyframes glitch {
      0%   { transform: translate(0,0); }
      20%  { transform: translate(-1px, 1px); }
      40%  { transform: translate(1px,-1px); }
      60%  { transform: translate(-1px,-1px); }
      80%  { transform: translate(1px, 1px); }
      100% { transform: translate(0,0); }
    }
    .glitch-text { animation: glitch 0.2s linear infinite; }

──────────────────────────────────────────
CENTER — md:col-span-6
(pointer-events-none flex items-end justify-center pb-8)
──────────────────────────────────────────
  [3D Globe / Reticle shows through from background layers]

  PLAYBACK CONTROLS (pointer-events-auto
    bg-surface-container-high/80 border border-outline-variant/40
    rounded-lg px-6 py-3 flex items-center gap-6
    shadow-2xl backdrop-blur-md):

    Button group (bg-surface-container-lowest/50 rounded p-1 flex):
      fast_rewind | play_arrow (active: bg-primary/10 border-primary/20) | fast_forward
      Each: icon button p-1.5 rounded hover:bg-surface-container-high
    Divider w-px h-6 bg-outline-variant/30
    Rate dropdown: "5x" + expand_more icon
      bg-surface-container border-outline-variant text-on-surface
    Divider
    IMPACT LOGGED button:
      report icon + "IMPACT LOGGED"
      bg-pulsar-red/10 border border-pulsar-red/50 text-pulsar-red
      animate-pulse

──────────────────────────────────────────
RIGHT HUD — md:col-span-3
──────────────────────────────────────────

VIEWPORT LAYERS:
  glass-panel rounded-lg p-4 pointer-events-auto
  Header: "Viewport Layers" JetBrains Mono uppercase text-[11px]
          border-b border-outline-variant/20 pb-2 mb-3
  5 checkboxes (form-checkbox w-4 h-4 rounded-sm text-surface-tint):
    ✓ Bulk Catalog (Point Primitives)   — text-primary
    ✓ Hero Orbits (Inertial)            — text-primary
    ✓ Conjunction Volumes               — text-primary
    □ Sensor FOV Cones                  — text-on-surface-variant
    ✓ Debris Cloud (Simulated)          — text-pulsar-red,
      checkbox text-pulsar-red border-pulsar-red
      sub-label pl-7: "EST. FRAGMENTS: 1,402"
        text-solar-orange text-[10px] uppercase

LIVE STATE VECTORS:
  glass-panel rounded-lg p-4 pointer-events-auto flex-1
  border border-pulsar-red/40 bg-pulsar-red/5
  Top pulsing bar: absolute w-full h-1 bg-pulsar-red animate-pulse

  Header: "Live State Vectors (ECI)"
    text-pulsar-red JetBrains Mono uppercase text-[11px]
    sensors_off icon animate-pulse
    border-b border-pulsar-red/30 pb-2 mb-3

  Error state (JetBrains Mono text-[11px] space-y-2):
    Error box: bg-pulsar-red/20 text-pulsar-red
               border border-pulsar-red/50 text-center p-2 rounded
               .glitch-text
      "[LOST SIGNAL / SIGNAL OVERLOAD]"
    OBJ_24946 [RX]  X: NaN  Y: NaN  Z: NaN  — text-pulsar-red
    OBJ_24946 [RV]  X: ERR  Y: ERR  Z: ERR  — text-pulsar-red
    "... DATA STREAM INTERRUPTED ..." — text-outline-variant opacity-50
    OBJ_22675 [RX]  X: NaN  Y: NaN  Z: NaN
    OBJ_22675 [RV]  X: ERR  Y: ERR  Z: ERR
    "... TLM TIMEOUT ..." — same dim style
    Critical box:
      bg-pulsar-red/10 border border-pulsar-red/30 p-2 rounded
      "CRITICAL: STRUCTURAL FAILURE DETECTED" animate-pulse font-bold
      "POSITIVE IMPACT CONFIRMED" bg-pulsar-red text-white
        inline-block px-1 rounded-sm mt-1
```

---

## SCREEN 09 — Phase 09: SDR Ground Station Monitor

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "SDR Ground Station Monitor"
ACTIVE NAV: Phase 08: Monitoring (query_stats icon)

BACKGROUND:
  fixed z-[-2] bg-[#050508]
  fixed z-[-1] grid: rgba(145,143,160,0.1) 100px lines, opacity 50%
  fixed scrim: radial-gradient(circle, transparent 40%, #050508 100%)

PAGE HEADER (flex justify-between items-end mb-4):
  Left:
    h1: "SDR Ground Station Monitor" Hanken Grotesk text-[28px]
    p:  "VHF APT Downlink / 137.x MHz"
        Inter text-on-surface-variant
  Right: glass-panel px-4 py-2 border-l-4 border-l-cyber-lime
    satellite_alt icon text-cyber-lime mr-2
    Sub-label: "Next AOS" text-[10px] uppercase text-on-surface-variant
    Value: "NOAA-15 in 00:14:22"
           JetBrains Mono text-cyber-lime font-bold text-[16px]

MAIN GRID: grid grid-cols-12 gap-panel-gap flex-1

──────────────────────────────────────────
LEFT COLUMN — col-span-12 lg:col-span-8
──────────────────────────────────────────

RF FRONT-END:
  glass-panel p-4 flex flex-col gap-4

  Header (flex justify-between items-center):
    Left:  settings_input_antenna icon text-primary
           + "RF Front-End" JetBrains Mono uppercase
    Right: "ACTIVE" badge — bg-cyber-lime text-[#050508]
           JetBrains Mono text-[10px] font-bold px-2 py-0.5

  3-column grid (grid grid-cols-3 gap-6 items-end):

    Col 1 — CENTER FREQ:
      Label: "Center Freq" text-[10px] uppercase tracking-widest
      Input row: text input value="137.620"
        JetBrains Mono text-surface-tint text-[20px] font-bold
        bg-surface-container border-outline-variant
        + "MHz" label text-on-surface-variant ml-2

    Col 2 — LNA GAIN:
      Label: "LNA Gain"
      Slider: min=0 max=49.6 value=38.6
              accent-color: #c1c1ff h-1
      Tick labels (flex justify-between mt-1):
        "0" | "38.6 dB" text-surface-tint center | "49.6"
        JetBrains Mono text-[10px]

    Col 3 — BIAS-TEE & STATUS:
      Bias-Tee row:
        label text-[11px] + custom toggle switch:
          outer: w-10 h-5 rounded-full bg-cyber-lime/20
                 border border-cyber-lime
          thumb: w-4 h-4 bg-cyber-lime rounded-full
                 translate-x-5 (ON state)
                 box-shadow: 0 0 8px rgba(204,255,0,0.8)
      SNR row:
        "SNR" label + "24.2 dB" text-cyber-lime
        JetBrains Mono font-bold text-[16px]

WATERFALL DISPLAY:
  glass-panel flex-1 flex flex-col min-h-[400px]

  Header (flex justify-between p-4 border-b border-outline-variant/20):
    waterfall_chart icon text-primary + "Baseband Waterfall"
    "BW: 120 kHz / FFT: 4096 / FPS: 30"
    text-on-surface-variant text-[12px]

  FFT SPECTRUM (h-28 bg-[#050508] border-b border-outline-variant/20 relative):
    Grid overlay: repeating-linear-gradient
      rgba(204,255,0,0.05) lines every 10px
    SVG (w-full h-full preserveAspectRatio="none" viewBox="0 0 100 100"):
      <defs>
        <linearGradient id="fftGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"  stop-color="#ccff00" stop-opacity="0.6"/>
          <stop offset="100%" stop-color="#ccff00" stop-opacity="0"/>
        </linearGradient>
      </defs>
      Fill: M0,100 L5,60 L10,55 L15,70 L20,45 L25,40 L30,35
             L35,30 L40,25 L45,20 L50,15 L55,22 L60,40 L65,70
             L70,60 L75,55 L80,65 L85,50 L90,60 L95,55 L100,60
             L100,100 Z  — fill: url(#fftGrad)
      Line: same path above, no fill, stroke=#ccff00 strokeWidth=1.5
            filter: drop-shadow(0 0 3px #ccff00)
      Carrier marker: vertical line at x=45 stroke=#ff3333 strokeWidth=0.5
        + red triangle at top pointing down fill=#ff3333

  WATERFALL (flex-1 bg-black overflow-hidden relative):
    @keyframes waterfallScroll {
      0%   { background-position: 0% 0%; }
      100% { background-position: 0% 100%; }
    }
    .waterfall-anim {
      background: linear-gradient(to bottom,
        #050508 0%, #131318 10%, #342fb7 30%,
        #ccff00 50%, #ff8c00 70%, #ff3333 85%, #050508 100%);
      background-size: 100% 200%;
      animation: waterfallScroll 8s linear infinite;
      mix-blend-mode: screen;
    }
    Scanline: absolute div w-full h-[100px]
      bg-gradient-to-b from-cyber-lime/20 to-transparent
      opacity-10
      @keyframes scanline { from{top:-100px} to{top:calc(100% + 100px)} }
      animation: scanline 6s linear infinite

──────────────────────────────────────────
RIGHT COLUMN — col-span-12 lg:col-span-4
──────────────────────────────────────────

ANTENNA TRACKING:
  glass-panel p-4 border-l-4 border-l-cyber-lime

  Header (flex justify-between items-center mb-4):
    explore icon text-primary + "Antenna Tracking"
    "TRACKING NOAA-15" badge animate-pulse text-cyber-lime
    bg-cyber-lime/10 border-cyber-lime/30 text-[10px]

  2-col gauge grid:
    Each gauge container: relative bg-surface-container-high/30
      border border-outline-variant/30 rounded-full
      aspect-square flex items-center justify-center shadow

    Layers (all absolute, centered):
      Outer dashed ring: w-full h-full border-2 border-dashed
        border-outline-variant/40 rounded-full
        animation: spin 60s linear infinite
      Inner ring: 80% size border border-outline-variant/20
      Needle: absolute w-0.5 h-[40%] bg-solar-orange
        origin-bottom bottom-1/2 left-1/2 -translate-x-1/2
        box-shadow: 0 0 8px #ff8c00
        transform: rotate(Xdeg)  ← Az: 142.5°, El: 34.1°

    Center display (bg-[#050508]/60 backdrop-blur-sm
      rounded-full p-3 text-center z-10):
      Value: "142.5°" or "34.1°" JetBrains Mono text-surface-tint
        Hanken Grotesk text-[18px] font-bold
      CMD:   "142.5°" or "34.2°" text-solar-orange text-[11px]

    Gauge labels below: "Azimuth" | "Elevation"
    text-on-surface-variant text-[11px] uppercase text-center

  Hardware row (mt-4 flex justify-between text-[11px]):
    "HW: Arduino Nano + SG90" text-on-surface-variant
    pulsing lime dot + "LINK OK" text-cyber-lime

PASS SCHEDULE:
  glass-panel p-4 flex flex-col gap-3

  Header: calendar_month icon text-primary + "Upcoming Passes"

  3 pass items:
    NOAA-15 (ACTIVE — bg-primary-container/10 border-primary/30):
      Name: "NOAA-15" text-cyber-lime font-bold
      AOS:  "14:22:10Z" text-cyber-lime JetBrains Mono (right)
      Row2: Max El: 68° | Freq: 137.620 MHz
    NOAA-19 (dim opacity-70): Max El: 42° | 137.100 MHz | 16:05:44Z
    METEOR-M2 (dim opacity-50): Max El: 81° | 137.900 MHz (LRPT) | 18:30:00Z

DECODED IMAGE GALLERY:
  glass-panel p-4

  Header: image icon text-primary + "Latest Decodes (APT)"

  2-col grid (grid grid-cols-2 gap-2):
    Each thumbnail card:
      relative p-1 bg-surface-container-highest/20
      border border-outline-variant/20 rounded
      hover:border-primary/50 transition cursor-pointer group

      4 corner brackets (absolute corners, w-2 h-2,
        border-t/b/l/r 2px solid primary/70):
        top-left:     border-t border-l
        top-right:    border-t border-r
        bottom-left:  border-b border-l
        bottom-right: border-b border-r

      Image area: aspect-square overflow-hidden bg-[#050508] rounded-sm
        Grainy B&W APT satellite texture
        (use bg-gradient-to-br from-gray-900 to-gray-700 as placeholder
         with noise overlay filter)

      Channel badge (absolute top-2 right-2):
        "CH: A/B" text-cyber-lime text-[6px]
        bg-black/60 px-1 py-0.5

      Hover overlay (absolute bottom-0 left-0 right-0
        bg-gradient-to-t from-black/90 to-transparent p-2
        translate-y-2 group-hover:translate-y-0 transition):
        Satellite name: text-surface-tint text-[9px] font-bold
        Timestamp: text-on-surface-variant text-[8px]

      Card 1: NOAA-15, 2023-10-24 14:00Z
      Card 2: NOAA-19, 2023-10-24 08:30Z
```

---

## SCREEN 10 — Phase 10: EOL / Final Report & Demo Dashboard

```
BUILD: Full-screen dark aerospace dashboard.
TITLE: "AstraShield — Phase 10: Final Report"
ACTIVE NAV: Phase 10: EOL (done_all icon, FILL=1)
  Active style adds: bg-gradient-to-r from-cyber-lime/10
TOPBAR brand: "ORBITAL COLLISION AVOIDANCE / FINAL REPORT"
  + verified_user icon text-cyber-lime (left of brand text)

BACKGROUND:
  bg-[#131318]
  radial-gradient(circle at 80% 20%,
    rgba(193,193,255,0.05) 0%, #131318 80%)
  grid overlay: rgba(145,143,160,0.03) lines 120px

MAIN CONTENT: max-w-[1440px] mx-auto space-y-8 pb-24 mt-4
  overflow-y-auto

──────────────────────────────────────────
SECTION 1 — EXECUTIVE SUMMARY
(grid grid-cols-1 xl:grid-cols-3 gap-6)
──────────────────────────────────────────

SUMMARY PANEL (xl:col-span-2):
  .glass-panel-premium =
    background: linear-gradient(145deg,
      rgba(232,232,255,0.08) 0%, rgba(19,19,24,0.6) 100%);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(193,193,255,0.2);
    box-shadow: 0 12px 40px rgba(0,0,0,0.5),
                inset 0 1px 0 rgba(255,255,255,0.1);
  rounded-xl p-8
  border-l-4 border-l-cyber-lime
  relative overflow-hidden

  Background watermark:
    absolute -right-20 -top-20 opacity-5 pointer-events-none
    public icon font-size: 300px text-surface-tint

  Header row:
    task_alt icon bg-cyber-lime/10 p-2.5 rounded-lg text-cyber-lime mr-3
    "Executive Summary" Hanken Grotesk text-[28px] font-bold

  Body text (mt-4 Inter text-on-surface-variant leading-relaxed):
    "Phase 10 Integration Complete. All orbital maneuvers and collision
    avoidance protocols have been executed successfully. The target asset
    has reached its End of Life (EOL) stable graveyard orbit. No further
    conjunction threats detected within the designated volume."

  Stats bar (mt-10 bg-surface-container-lowest/50
    border border-outline-variant/10 p-6 rounded-lg
    grid grid-cols-3 gap-6 divide-x divide-outline-variant/20):

    Stat 1 — Mission Status:
      label: "Mission Status" text-[11px] uppercase text-on-surface-variant
      value row: pulsing lime dot + "TERMINAL STABLE"
        text-cyber-lime JetBrains Mono text-[16px] font-bold

    Stat 2 — Time to Safe Mode:
      label: "Time to Safe Mode"
      value: "00:00:00" JetBrains Mono text-[24px] text-on-surface font-bold

    Stat 3 — Final ΔV:
      label: "Final ΔV Expended"
      value: "14.2 m/s" JetBrains Mono text-[24px] text-on-surface font-bold

FINAL CHECKLIST (glass-panel rounded-xl p-8
  bg-surface-container-lowest/60):

  Header:
    checklist_rtl icon bg-primary/10 p-2.5 rounded-lg text-primary
    "Final Submission Checklist" Hanken Grotesk text-[20px] font-bold

  4 checklist items (space-y-3 mt-6):
    Each: flex items-center gap-4 p-3.5 rounded-lg
          border bg-surface-container-low/40

    Item 1 (COMPLETE — cyber-lime):
      check_circle icon bg-cyber-lime/10 border-cyber-lime/50
        text-cyber-lime p-1.5 rounded-lg
        box-shadow: 0 0 10px rgba(204,255,0,0.2)
      "Trajectory Data Package (TDP) Compiled"
        line-through text-on-surface-variant (strike on complete)

    Item 2 (COMPLETE): "Post-Maneuver Ephemeris Generated"
    Item 3 (COMPLETE): "Regulatory Compliance Report (FCC/ITU)"

    Item 4 (PENDING — pulsing):
      Container: bg-primary/5 border-primary/50
        box-shadow: 0 0 15px rgba(193,193,255,0.1)
      Icon: pending icon bg-primary/10 border-primary/20 text-primary
        animate-pulse
      Text: "Awaiting Final Executive Sign-off" text-on-surface (no strike)
      "Pending" badge (right):
        border border-primary/20 bg-primary/5 text-primary
        JetBrains Mono text-[10px] uppercase
        pulsing ring animation

──────────────────────────────────────────
SECTION 2 — VERIFICATION
(grid grid-cols-1 lg:grid-cols-2 gap-6)
──────────────────────────────────────────

VALLADO VERIFICATION:
  glass-panel rounded-xl p-8
  hover:border-primary/40 transition

  Header:
    model_training icon bg-primary/10 text-primary p-2 rounded-lg
    "Vallado Verification" Hanken Grotesk text-[20px]
    "Verified" badge (right): pulsing lime dot +
      border-cyber-lime/30 bg-cyber-lime/5 text-cyber-lime

  Data table (JetBrains Mono text-[14px] space-y-3 mt-6
    divide-y divide-outline-variant/10):
    Each row: flex justify-between py-2
    Model Version:      SGP4 Rev. 2023.1    text-on-surface
    Prop. Error Margin: < 0.001%             text-cyber-lime font-bold
    Epoch Sync:         J2000.0              text-on-surface
    Integrity Check:    PASS                 text-cyber-lime font-bold

ISS CONSTRAINT CHECKS:
  Same layout, different data:
  Min Separation (Radial): 42.5 km
  Keep-Out Sphere:         CLEAR            text-cyber-lime
  Next Conjunction Prob.:  0.0000000001
  Status:                  PASS             text-cyber-lime font-bold

──────────────────────────────────────────
SECTION 3 — DEMO PLAYBACK SEQUENCE
──────────────────────────────────────────
  Section header:
    movie icon text-surface-tint mr-3
    "Demo Playback Sequence" Hanken Grotesk text-[24px] font-bold

  4-card grid (grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6):

  Each card: glass-panel rounded-xl p-6 text-left
    border hover:shadow transition group flex flex-col h-full
    bg-gradient-to-br from-surface-container-lowest/80 to-surface-container/50
    relative overflow-hidden cursor-pointer

    Top accent bar:
      absolute top-0 left-0 right-0 h-1
      default: bg-[color]/30
      group-hover: bg-[color] (full opacity) transition-colors

    Act label row (flex justify-between items-center mb-3):
      "Act N" JetBrains Mono text-[12px] text-[color]/80
      play_arrow icon button:
        bg-surface-container-high/80 p-1.5 rounded-full
        hover:bg-[color]/20 hover:text-[color]

    Title: Hanken Grotesk text-[18px] font-bold text-on-surface
    Desc:  Inter text-on-surface-variant text-[14px] mt-2 flex-1

  ACT 1 — THE CROWDED SKY:
    color: primary (#c1c1ff)
    hover:border-primary/60 hover:shadow-[0_8px_30px_rgba(193,193,255,0.15)]
    Title: "The Crowded Sky"
    Desc:  "Initial constellation assessment and threat identification."

  ACT 2 — THE COLLISION:
    color: pulsar-red (#ff3333)
    Icon: warning (left of act label)
    hover:border-pulsar-red/60 hover:shadow-pulsar-red
    Title: "The Collision"
    Desc:  "Simulated TCA intersect and structural failure probability."

  ACT 3 — THE DODGE:
    color: solar-orange (#ff8c00)
    Icon: route
    Title: "The Dodge"
    Desc:  "Calculated burn execution and trajectory divergence."

  ACT 4 — SDR PASS:
    color: cyber-lime (#ccff00)
    Icon: cell_tower
    Title: "SDR Pass"
    Desc:  "Ground station handoff and final telemetry validation."

──────────────────────────────────────────
FINAL FOOTER
──────────────────────────────────────────
  text-center pt-8 mt-8 border-t border-outline-variant/20
  "ASTRASHIELD MISSION CONTROL SYSTEM"
    JetBrains Mono text-[11px] text-outline-variant uppercase tracking-widest
  "Phase 10: End of Life — Mission Complete"
    text-cyber-lime text-[13px] JetBrains Mono mt-1
```

---

## HOW TO WIRE ALL 10 SCREENS INTO A WORKING SPA

```
──────────────────────────────────────────
OPTION A: File-per-screen with nav links
──────────────────────────────────────────
File names:
  phase_01.html  phase_02.html  phase_03.html  phase_04.html  phase_05.html
  phase_06.html  phase_07.html  phase_08.html  phase_09.html  phase_10.html

In each sidebar nav item, replace href="#" with:
  <a href="phase_01.html"> ... </a>
Do NOT use target="_blank" — all navigation should stay in-tab.

──────────────────────────────────────────
OPTION B: iframe shell (recommended)
──────────────────────────────────────────
Create index.html:
  Sidebar on left (w-64 fixed)
  <iframe id="content" class="flex-1 ml-64 h-screen border-none"
    src="phase_01.html"></iframe>

Sidebar nav links:
  onclick="document.getElementById('content').src='phase_0X.html'; return false;"

──────────────────────────────────────────
COMMON BUGS TO AVOID
──────────────────────────────────────────
  ✗ WRONG: body { display: flex; flex-direction: column;
                  justify-content: center; align-items: center; }
           → Causes the "small diagonal box" bug
  ✓ RIGHT:  body { display: flex; }
             sidebar (w-64) + main (flex-1) as direct children
             main content: md:ml-64 pt-16 p-6

  ✗ WRONG: max-w-2xl mx-auto on body or main wrapper
  ✓ RIGHT:  NO max-width on body — full-width dashboard

  ✗ WRONG: Forgetting md:ml-64 pt-16 on main
  ✓ RIGHT:  Always offset for fixed sidebar (w-64) + topbar (h-16)

  ✗ WRONG: Using overflow-hidden on main for non-HUD screens
  ✓ RIGHT:  Use overflow-y-auto or min-h-screen on main
             Only use overflow-hidden on the HUD screen (screen 08)

──────────────────────────────────────────
SHARED ASSETS CHECKLIST
──────────────────────────────────────────
  Google Fonts link (all 4 fonts in one <link>):
    https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;600;700
    &family=Inter:wght@400;500;600
    &family=JetBrains+Mono:wght@400;500;700
    &family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,0,0
    &display=swap

  Material Symbols icon usage:
    <span class="material-symbols-outlined">icon_name</span>
    For FILL=1: add font-variation-settings: 'FILL' 1 to the span

  Tailwind CDN:
    <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>

  Dark mode:
    Add class="dark" to <html> tag
    Add bg-surface text-on-surface to <body>
```
