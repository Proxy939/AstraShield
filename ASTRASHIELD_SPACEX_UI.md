# AstraShield -> SpaceX-Style UI Redesign (copy-paste guide)

**Goal:** reskin every surface (landing + globe dashboard + all 11 phase screens) to match the spacex.com aesthetic - pure black/white, uppercase condensed type (D-DIN), hairline borders, sharp corners, huge negative space, restrained motion - **without video** and **without touching any Python/JS logic or the `timeline.json` contract**. This is presentation-only.

## What you'll create / change
1. `web/assets/fonts/` - self-hosted D-DIN (offline-safe; replaces Google Fonts).
2. `web/css/spacex.css` - the master design system (tokens, type, nav, buttons, hero, sections, footer).
3. `web/css/spacex-dashboard.css` - overrides that reskin the Cesium globe HUD.
4. `web/index.html` (landing/dashboard entry) and `web/landing/index.html` - SpaceX hero.
5. A shared **screen shell** pasted into each of the 11 `web/assets/screens/*/index.html`.

## Design principles (the "SpaceX language", decoded)
- **Color:** `#000` black, `#fff` white, a few cool grays. No accent color in the chrome. Extreme contrast.
- **Type:** uppercase, condensed, wide letter-spacing on labels/nav; tight on giant headlines. Font = **D-DIN / D-DIN Condensed**.
- **Shape:** **sharp corners** (border-radius 0), 1px hairline dividers, thin outlined buttons that invert on hover.
- **Layout:** full-viewport sections, content anchored low (bottom-center/left), generous whitespace, constrained max-width.
- **Motion:** slow fades / reveals only. No bounce.
- **Keep:** the colorblind-safe risk colors (orange/yellow/teal) ONLY on the globe points + legend + risk chips. Everything else is monochrome.

---

## STEP 0 - Self-host the D-DIN font (offline-safe)

SpaceX's exact wordmark font is proprietary; **D-DIN** is the closest free, self-hostable match (free for commercial use).

1. Download the free **D-DIN** family (regular + bold + condensed). You need these four faces as `.woff2`:
   - `D-DIN.woff2`, `D-DIN-Bold.woff2`, `D-DIN-Condensed.woff2`, `D-DIN-Condensed-Bold.woff2`
2. If you only have `.ttf`/`.otf`, convert to woff2 (fonttools is fine):
   ```bash
   pip install fonttools brotli
   python -c "from fontTools.ttLib import TTFont; f=TTFont('D-DIN.ttf'); f.flavor='woff2'; f.save('D-DIN.woff2')"
   ```
3. Put all four files in `web/assets/fonts/`.
4. **Delete the Google Fonts `<link>`** from `web/landing/index.html` (the `fonts.googleapis.com` lines). It breaks your WiFi-off requirement; the self-hosted faces replace it.

---

## STEP 1 - Create `web/css/spacex.css`

This is the shared design system. Every surface links it. Create the file with exactly this content:

```css
/* ===========================================================
   AstraShield - SpaceX-style design system (spacex.css)
   Pure black/white, D-DIN, sharp corners, hairline borders.
   Offline: fonts are self-hosted under ../assets/fonts/.
   =========================================================== */

/* ---- Self-hosted fonts (no network) ---- */
@font-face {
  font-family: "D-DIN";
  src: url("../assets/fonts/D-DIN.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "D-DIN";
  src: url("../assets/fonts/D-DIN-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "D-DIN Condensed";
  src: url("../assets/fonts/D-DIN-Condensed.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "D-DIN Condensed";
  src: url("../assets/fonts/D-DIN-Condensed-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}

/* ---- Design tokens ---- */
:root {
  --c-black: #000000;
  --c-bg: #0b0b0b;
  --c-bg-elev: #121212;
  --c-white: #ffffff;
  --c-gray-100: #f2f2f2;
  --c-gray-300: #c9c9c9;
  --c-gray-500: #8a8a8a;
  --c-gray-700: #3a3a3a;
  --c-line: rgba(255, 255, 255, 0.16);
  --c-line-strong: rgba(255, 255, 255, 0.32);
  --c-scrim: rgba(0, 0, 0, 0.45);

  /* functional risk colors - keep colorblind-safe (Okabe-Ito) */
  --risk-high: #e69f00;
  --risk-mid: #f0e442;
  --risk-low: #009e73;
  --risk-catalog: #8fa3b8;
  --hero-mark: #d55e00;

  --font-display: "D-DIN Condensed", "Saira Condensed", system-ui, sans-serif;
  --font-body: "D-DIN", "Inter", system-ui, -apple-system, sans-serif;

  --track-nav: 0.18em;
  --track-label: 0.24em;
  --track-head: 0.02em;

  --pad-page: clamp(20px, 5vw, 80px);
  --maxw: 1280px;
}

/* ---- Reset / base ---- */
* {
  box-sizing: border-box;
}
html,
body {
  margin: 0;
  padding: 0;
  background: var(--c-black);
  color: var(--c-white);
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
img {
  display: block;
  max-width: 100%;
}
a {
  color: inherit;
  text-decoration: none;
}

/* ---- Type scale ---- */
.sx-eyebrow {
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: var(--track-label);
  font-size: 13px;
  color: var(--c-gray-300);
}
.sx-h1 {
  font-family: var(--font-display);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: var(--track-head);
  line-height: 0.98;
  font-size: clamp(34px, 6.5vw, 88px);
  margin: 0;
}
.sx-h2 {
  font-family: var(--font-display);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  line-height: 1.02;
  font-size: clamp(26px, 3.6vw, 48px);
  margin: 0 0 18px;
}
.sx-label {
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: var(--track-label);
  font-size: 12px;
  color: var(--c-gray-500);
}
.sx-lead {
  font-size: clamp(15px, 1.4vw, 19px);
  color: var(--c-gray-300);
  max-width: 56ch;
}
.sx-mono {
  font-family: ui-monospace, "JetBrains Mono", Menlo, Consolas, monospace;
}

/* ---- Top navigation (SpaceX style) ---- */
.sx-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px var(--pad-page);
}
.sx-nav__brand {
  font-family: var(--font-display);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.32em;
  font-size: 22px;
}
.sx-nav__links {
  display: flex;
  gap: 36px;
}
.sx-nav__links a {
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: var(--track-nav);
  font-size: 13px;
  opacity: 0.86;
  transition: opacity 0.2s ease;
}
.sx-nav__links a:hover {
  opacity: 1;
}
.sx-nav__menu {
  display: none;
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: var(--track-nav);
  font-size: 13px;
  cursor: pointer;
}

/* ---- Buttons (outlined, invert on hover, sharp) ---- */
.sx-btn {
  display: inline-block;
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: var(--track-nav);
  font-size: 13px;
  color: var(--c-white);
  background: transparent;
  border: 1px solid var(--c-white);
  border-radius: 0;
  padding: 13px 30px;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease;
}
.sx-btn:hover {
  background: var(--c-white);
  color: var(--c-black);
}
.sx-btn--solid {
  background: var(--c-white);
  color: var(--c-black);
}
.sx-btn--solid:hover {
  background: transparent;
  color: var(--c-white);
}
.sx-btn--ghost {
  border-color: var(--c-line-strong);
  color: var(--c-gray-100);
}

/* ---- Hero (full viewport, content anchored low) ---- */
.sx-hero {
  position: relative;
  height: 100vh;
  width: 100%;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  text-align: center;
  padding: 0 var(--pad-page) 13vh;
}
.sx-hero__media {
  position: absolute;
  inset: 0;
  z-index: 0;
}
.sx-hero__scrim {
  position: absolute;
  inset: 0;
  z-index: 1;
  background: linear-gradient(to bottom, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.75) 100%);
  pointer-events: none;
}
.sx-hero__inner {
  position: relative;
  z-index: 2;
  max-width: 900px;
}
.sx-hero .sx-eyebrow {
  display: block;
  margin-bottom: 18px;
}
.sx-hero__cta {
  display: flex;
  gap: 16px;
  justify-content: center;
  margin-top: 34px;
  flex-wrap: wrap;
}
.sx-scroll-cue {
  position: absolute;
  bottom: 26px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 2;
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: var(--track-label);
  font-size: 11px;
  color: var(--c-gray-300);
  opacity: 0.85;
}

/* ---- Pure-CSS starfield (offline hero media, no video/image needed) ---- */
.sx-starfield {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(1px 1px at 20% 30%, #fff, transparent),
    radial-gradient(1px 1px at 70% 20%, #cfd8ff, transparent),
    radial-gradient(1.5px 1.5px at 40% 70%, #fff, transparent),
    radial-gradient(1px 1px at 85% 60%, #b9c6ff, transparent),
    radial-gradient(1px 1px at 55% 45%, #fff, transparent),
    radial-gradient(2px 2px at 15% 80%, #fff, transparent),
    #000;
  animation: sx-drift 120s linear infinite;
}
@keyframes sx-drift {
  from {
    background-position: 0 0, 0 0, 0 0, 0 0, 0 0, 0 0, 0 0;
  }
  to {
    background-position: 0 -600px, 0 -400px, 0 -800px, 0 -300px, 0 -500px, 0 -700px, 0 0;
  }
}

/* ---- Full-screen content sections ---- */
.sx-section {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 14vh var(--pad-page);
  border-top: 1px solid var(--c-line);
  max-width: var(--maxw);
  margin: 0 auto;
}
.sx-section--tight {
  min-height: auto;
  padding: 10vh var(--pad-page);
}
.sx-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1px;
  background: var(--c-line);
  border: 1px solid var(--c-line);
  margin-top: 32px;
}
.sx-card {
  background: var(--c-black);
  padding: 28px 26px;
}
.sx-card .sx-label {
  display: block;
  margin-bottom: 10px;
}
.sx-stat {
  font-family: var(--font-display);
  font-weight: 700;
  font-size: clamp(28px, 3vw, 44px);
  line-height: 1;
}

/* ---- Footer ---- */
.sx-footer {
  border-top: 1px solid var(--c-line);
  padding: 26px var(--pad-page);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}
.sx-footer a,
.sx-footer span {
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: var(--track-nav);
  font-size: 11px;
  color: var(--c-gray-500);
}
.sx-footer__links {
  display: flex;
  gap: 26px;
  flex-wrap: wrap;
}

/* ---- Risk chips (keep functional colors) ---- */
.sx-chip {
  display: inline-block;
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: 0.12em;
  font-size: 11px;
  padding: 3px 10px;
  border: 1px solid currentColor;
  border-radius: 0;
}
.sx-chip--high { color: var(--risk-high); }
.sx-chip--mid { color: var(--risk-mid); }
.sx-chip--low { color: var(--risk-low); }

/* ---- Reveal-on-scroll (restrained) ---- */
.sx-reveal {
  opacity: 0;
  transform: translateY(18px);
  transition: opacity 0.7s ease, transform 0.7s ease;
}
.sx-reveal.is-visible {
  opacity: 1;
  transform: none;
}

/* ---- Responsive ---- */
@media (max-width: 760px) {
  .sx-nav__links { display: none; }
  .sx-nav__menu { display: block; }
}
```

*(continued in the next sections: dashboard overrides, the landing HTML, and the 11-screen shell.)*

---

## STEP 2 - Create `web/css/spacex-dashboard.css` (reskins the Cesium globe HUD)

This layers **on top of** your existing `style.css` and only changes the look (monochrome chrome, sharp corners, uppercase HUD), while **keeping the colorblind-safe risk colors** on events/legend. Link it AFTER `style.css`. Create the file:

```css
/* ===========================================================
   AstraShield - SpaceX skin for the Cesium dashboard.
   Load AFTER css/style.css and css/spacex.css.
   =========================================================== */

:root {
  --bg: #000000;
  --panel-bg: rgba(0, 0, 0, 0.55);
  --panel-border: rgba(255, 255, 255, 0.16);
  --text: #ffffff;
  --text-muted: #8a8a8a;
  --accent: #ffffff;
}

body {
  font-family: "D-DIN", system-ui, sans-serif;
}

/* Top HUD -> mission-console bar */
#hud {
  height: 56px;
  background: linear-gradient(to bottom, rgba(0,0,0,0.85), rgba(0,0,0,0.45));
  border-bottom: 1px solid var(--panel-border);
  backdrop-filter: blur(6px);
}
#hud .title {
  font-family: "D-DIN Condensed", sans-serif;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.22em;
  font-size: 16px;
}
#hud .time {
  color: var(--text);
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--panel-border);
  border-radius: 0;
  letter-spacing: 0.08em;
}
#hud .status {
  text-transform: uppercase;
  letter-spacing: 0.18em;
  font-size: 10px;
}

/* Buttons -> outlined, sharp, invert on hover */
#hud button,
#maneuver-panel button {
  background: transparent;
  border: 1px solid var(--c-white, #fff);
  border-radius: 0;
  color: #fff;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  font-family: "D-DIN Condensed", sans-serif;
  font-size: 12px;
  transition: background 0.2s ease, color 0.2s ease;
}
#hud button:hover,
#maneuver-panel button:hover {
  background: #fff;
  color: #000;
  filter: none;
}
#maneuver-panel button {
  margin-top: 10px;
}
#maneuver-panel button:disabled {
  border-color: var(--panel-border);
  color: var(--text-muted);
  background: transparent;
}

/* Panels -> glass, hairline, square */
#left-panel,
.panel {
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid var(--panel-border);
  border-radius: 0;
  box-shadow: none;
  backdrop-filter: blur(8px);
}
#left-panel h3,
.panel h3 {
  color: #fff;
  text-transform: uppercase;
  letter-spacing: 0.22em;
  font-family: "D-DIN Condensed", sans-serif;
  border-bottom: 1px solid var(--panel-border);
}

/* Event rows keep the risk color as a left rule */
.event-item {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 0;
}
.event-item:hover {
  background: rgba(255, 255, 255, 0.08);
}

/* Delta-v readout */
#maneuver-panel .delta-v {
  color: #fff;
  font-family: "D-DIN Condensed", sans-serif;
  letter-spacing: 0.04em;
}

/* Alert toast -> sharp, mono with risk accent border */
.alert-toast {
  border-radius: 0;
  background: #000;
  color: #fff;
  border: 1px solid var(--risk-high, #e69f00);
  text-transform: uppercase;
  letter-spacing: 0.14em;
  font-family: "D-DIN Condensed", sans-serif;
}

/* Legend + key hint -> square, hairline */
#legend,
#key-hint {
  background: rgba(0, 0, 0, 0.6);
  border: 1px solid var(--panel-border);
  border-radius: 0;
  text-transform: uppercase;
  letter-spacing: 0.14em;
}
```

> The risk colors (`--high-risk`, `--low-risk`, etc.) from your original `style.css` still drive `.event-item` left borders and the `.legend-dot` swatches, so the globe stays colorblind-safe. Only the chrome went monochrome.

---

## STEP 3 - Replace `web/index.html` (SpaceX entry that flies into the globe)

This keeps your real Cesium dashboard as the product, but frames the entry like SpaceX: full-bleed black, uppercase brand nav, big headline anchored low, outlined CTAs. The globe mounts behind the hero; the CTA reveals the HUD. Paste this whole file:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ASTRASHIELD</title>
  <link rel="stylesheet" href="css/spacex.css">
  <link rel="stylesheet" href="css/style.css">
  <link rel="stylesheet" href="css/spacex-dashboard.css">
  <link rel="stylesheet"
        href="assets/cesium/Build/Cesium/Widgets/widgets.css"
        onerror="this.href='https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium/Widgets/widgets.css'">
  <script src="assets/satellite.min.js"></script>
  <script>
    var LOCAL_JS = 'assets/cesium/Build/Cesium/Cesium.js';
    var CDN_JS = 'https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium/Cesium.js';
    function bootCesium() {
      if (typeof Cesium !== 'undefined' && Cesium.buildModuleUrl) {
        Cesium.buildModuleUrl.setBaseUrl('assets/cesium/Build/Cesium/');
        if (Cesium.Ion) Cesium.Ion.defaultAccessToken = undefined;
      }
      document.dispatchEvent(new Event('cesium-ready'));
    }
    var s = document.createElement('script');
    s.src = LOCAL_JS;
    s.onload = bootCesium;
    s.onerror = function () {
      var c = document.createElement('script');
      c.src = CDN_JS; c.onload = bootCesium; document.head.appendChild(c);
    };
    document.head.appendChild(s);
  </script>
  <style>
    html, body { height: 100%; overflow: hidden; }
    /* hero overlay sits above the globe until the user enters */
    #sx-entry {
      position: fixed;
      inset: 0;
      z-index: 1500;
      transition: opacity 0.8s ease, visibility 0.8s ease;
    }
    #sx-entry.is-hidden { opacity: 0; visibility: hidden; }
    /* globe fills the screen behind everything */
    #cesiumContainer { z-index: 0; }
    /* HUD hidden until entry */
    .hud-hidden #hud,
    .hud-hidden #left-panel,
    .hud-hidden #right-panel,
    .hud-hidden #legend,
    .hud-hidden #key-hint { display: none !important; }
  </style>
</head>
<body class="hud-hidden">
  <!-- The live Cesium globe is the hero media -->
  <div id="cesiumContainer"></div>

  <!-- SpaceX-style entry overlay -->
  <div id="sx-entry" class="sx-hero">
    <div class="sx-hero__media sx-starfield"></div>
    <div class="sx-hero__scrim"></div>

    <nav class="sx-nav">
      <div class="sx-nav__brand">ASTRASHIELD</div>
      <div class="sx-nav__links">
        <a href="#mission">MISSION</a>
        <a href="#capabilities">CAPABILITIES</a>
        <a href="landing/index.html">OVERVIEW</a>
        <a href="#" id="sx-enter-top">CONSOLE</a>
      </div>
      <div class="sx-nav__menu" id="sx-menu">MENU</div>
    </nav>

    <div class="sx-hero__inner">
      <span class="sx-eyebrow">AUTONOMOUS ORBITAL COLLISION AVOIDANCE</span>
      <h1 class="sx-h1">PROTECTING<br>THE ORBITAL DOMAIN</h1>
      <div class="sx-hero__cta">
        <button class="sx-btn sx-btn--solid" id="sx-enter">ENTER MISSION CONTROL</button>
        <a class="sx-btn" href="landing/index.html">LEARN MORE</a>
      </div>
    </div>
    <div class="sx-scroll-cue">LIVE 3D TRACKING</div>
  </div>

  <!-- existing HUD markup expected by js/*.js stays here -->
  <!-- (Keep whatever HUD DOM your current index.html had below this line) -->

  <script src="assets/socket.io.min.js"></script>
  <script src="js/socket.js"></script>
  <script src="js/catalog.js"></script>
  <script src="js/render.js"></script>
  <script src="js/events.js"></script>
  <script src="js/recommendation.js"></script>
  <script src="js/maneuver.js"></script>
  <script src="js/main.js"></script>
  <script>
    (function () {
      function enter() {
        document.getElementById('sx-entry').classList.add('is-hidden');
        document.body.classList.remove('hud-hidden');
        window.dispatchEvent(new Event('resize')); // let Cesium relayout
      }
      var b = document.getElementById('sx-enter');
      var t = document.getElementById('sx-enter-top');
      if (b) b.addEventListener('click', enter);
      if (t) t.addEventListener('click', function (e) { e.preventDefault(); enter(); });
    })();
  </script>
</body>
</html>
```

> IMPORTANT: paste your existing HUD DOM (the `#hud`, `#left-panel`, `#right-panel`, `#legend`, `#key-hint` markup that `js/*.js` reads) where the comment says so. Don't drop those elements or the dashboard JS will error. If your current `index.html` already contains them, just merge: add the `spacex.css` + `spacex-dashboard.css` links, the `#sx-entry` overlay, the `hud-hidden` body class, and the entry script.

---

## STEP 4 - Replace `web/landing/index.html` (the marketing/overview page)

This is the most literal SpaceX treatment: black hero with a starfield, an uppercase headline anchored low, then full-screen scroll sections. Note the `../css/` paths (it's one level down). Paste this whole file:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ASTRASHIELD - ORBITAL COLLISION AVOIDANCE</title>
  <meta name="description" content="Real-time conjunction assessment, explainable ML risk scoring, and offline SDR pass prediction.">
  <link rel="stylesheet" href="../css/spacex.css">
</head>
<body>
  <nav class="sx-nav">
    <div class="sx-nav__brand">ASTRASHIELD</div>
    <div class="sx-nav__links">
      <a href="#mission">MISSION</a>
      <a href="#capabilities">CAPABILITIES</a>
      <a href="#pipeline">PIPELINE</a>
      <a href="../index.html">MISSION CONTROL</a>
    </div>
    <div class="sx-nav__menu">MENU</div>
  </nav>

  <!-- HERO -->
  <header class="sx-hero">
    <div class="sx-hero__media sx-starfield"></div>
    <div class="sx-hero__scrim"></div>
    <div class="sx-hero__inner">
      <span class="sx-eyebrow">DEFENDING LOW EARTH ORBIT</span>
      <h1 class="sx-h1">SEE THE THREAT<br>BEFORE IT HAPPENS</h1>
      <div class="sx-hero__cta">
        <a class="sx-btn sx-btn--solid" href="../index.html">ENTER MISSION CONTROL</a>
        <a class="sx-btn" href="#capabilities">EXPLORE</a>
      </div>
    </div>
    <div class="sx-scroll-cue">SCROLL</div>
  </header>

  <!-- MISSION -->
  <section class="sx-section sx-reveal" id="mission">
    <span class="sx-eyebrow">MISSION</span>
    <h2 class="sx-h2">AUTONOMOUS CONJUNCTION ASSESSMENT FOR THE NEW SPACE AGE</h2>
    <p class="sx-lead">AstraShield ingests live catalog data, propagates every object, screens for close approaches, scores collision risk with explainable machine learning, and proposes avoidance maneuvers - end to end, in real time, fully offline-capable.</p>
  </section>

  <!-- CAPABILITIES -->
  <section class="sx-section sx-reveal" id="capabilities">
    <span class="sx-eyebrow">CAPABILITIES</span>
    <h2 class="sx-h2">ONE PIPELINE. TEN PHASES.</h2>
    <div class="sx-grid">
      <div class="sx-card">
        <span class="sx-label">INGEST</span>
        <div class="sx-stat">1,500</div>
        <p class="sx-lead">objects tracked per cycle from live TLE catalogs.</p>
      </div>
      <div class="sx-card">
        <span class="sx-label">PROPAGATE</span>
        <div class="sx-stat">7 DAYS</div>
        <p class="sx-lead">SGP4 propagation at 60-second resolution.</p>
      </div>
      <div class="sx-card">
        <span class="sx-label">SCREEN</span>
        <div class="sx-stat">5 KM</div>
        <p class="sx-lead">cKDTree broad-phase close-approach gate.</p>
      </div>
      <div class="sx-card">
        <span class="sx-label">EXPLAIN</span>
        <div class="sx-stat">SHAP</div>
        <p class="sx-lead">every risk score is fully attributable.</p>
      </div>
    </div>
  </section>

  <!-- PIPELINE -->
  <section class="sx-section sx-reveal" id="pipeline">
    <span class="sx-eyebrow">PIPELINE</span>
    <h2 class="sx-h2">INGEST -> PROPAGATE -> SCREEN -> PREDICT -> PLAN</h2>
    <p class="sx-lead">A deterministic, testable data flow. Each phase writes a frozen timeline contract that the backend and 3D globe read - so the demo is reproducible every run.</p>
    <div class="sx-hero__cta" style="justify-content:flex-start;">
      <a class="sx-btn sx-btn--solid" href="../index.html">LAUNCH THE GLOBE</a>
    </div>
  </section>

  <footer class="sx-footer">
    <span>(C) 2026 ASTRASHIELD</span>
    <div class="sx-footer__links">
      <a href="#mission">MISSION</a>
      <a href="#capabilities">CAPABILITIES</a>
      <a href="../index.html">MISSION CONTROL</a>
    </div>
  </footer>

  <script>
    // Restrained reveal-on-scroll
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) en.target.classList.add('is-visible');
      });
    }, { threshold: 0.15 });
    document.querySelectorAll('.sx-reveal').forEach(function (el) { io.observe(el); });
  </script>
</body>
</html>
```

---

## STEP 5 - Reskin the 11 phase screens (`web/assets/screens/*/index.html`)

These are currently static Tailwind-CDN mockups with their own fonts. To make them SpaceX + offline, apply the **same 4 edits** to each of the 11 files:

**5a.** In `<head>`, REMOVE the Tailwind CDN `<script>` and any Google Fonts `<link>`, then ADD (path is three levels up from a screen folder):
```html
  <link rel="stylesheet" href="../../../css/spacex.css">
  <link rel="stylesheet" href="../../../css/spacex-screens.css">
```

**5b.** Set the body tag to:
```html
<body class="sx-screen">
```

**5c.** Paste this shared header right after `<body ...>` (change the two labels per phase):
```html
  <nav class="sx-nav">
    <div class="sx-nav__brand">ASTRASHIELD</div>
    <div class="sx-nav__links">
      <a href="../../../index.html">MISSION CONTROL</a>
      <a href="../../../landing/index.html">OVERVIEW</a>
    </div>
    <div class="sx-nav__menu">MENU</div>
  </nav>
  <header class="sx-screen__head">
    <span class="sx-eyebrow">PHASE 04</span>
    <h1 class="sx-h2">CONJUNCTION DETECTION</h1>
  </header>
  <main class="sx-screen__body">
    <!-- existing screen content goes here -->
```

**5d.** Just before `</body>`, close the wrapper and add the footer:
```html
  </main>
  <footer class="sx-footer">
    <span>(C) 2026 ASTRASHIELD</span>
    <div class="sx-footer__links">
      <a href="../../../index.html">MISSION CONTROL</a>
    </div>
  </footer>
```

### Create `web/css/spacex-screens.css` (makes the mockups inherit the look)

```css
/* ===========================================================
   AstraShield - SpaceX skin for the 11 static phase screens.
   Load AFTER spacex.css. Neutralizes leftover Tailwind look.
   =========================================================== */

body.sx-screen {
  background: var(--c-black);
  color: var(--c-white);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.sx-screen__head {
  padding: 120px var(--pad-page) 24px;
  border-bottom: 1px solid var(--c-line);
}
.sx-screen__head .sx-eyebrow {
  display: block;
  margin-bottom: 12px;
}
.sx-screen__body {
  flex: 1;
  padding: 40px var(--pad-page) 64px;
  max-width: var(--maxw);
  width: 100%;
  margin: 0 auto;
}

/* Tame common Tailwind-ish blocks into the mono system */
body.sx-screen .card,
body.sx-screen [class*="rounded"],
body.sx-screen [class*="shadow"] {
  background: rgba(255, 255, 255, 0.03) !important;
  border: 1px solid var(--c-line) !important;
  border-radius: 0 !important;
  box-shadow: none !important;
}
body.sx-screen h1,
body.sx-screen h2,
body.sx-screen h3 {
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
body.sx-screen table {
  width: 100%;
  border-collapse: collapse;
}
body.sx-screen th,
body.sx-screen td {
  border: 1px solid var(--c-line);
  padding: 10px 12px;
  text-align: left;
}
body.sx-screen th {
  font-family: var(--font-display);
  text-transform: uppercase;
  letter-spacing: 0.16em;
  font-size: 12px;
  color: var(--c-gray-300);
}
/* Keep functional risk colors usable on dark */
body.sx-screen .text-red-500,
body.sx-screen .high { color: var(--risk-high) !important; }
body.sx-screen .text-green-500,
body.sx-screen .low { color: var(--risk-low) !important; }
```

> The 11 screens are *design mockups*, not wired to the backend. The shell above makes them visually consistent with the SpaceX system fast. If a given screen relies heavily on Tailwind utility classes for layout, you may need a few per-file spacing tweaks - but type, color, and chrome will already be on-brand from `spacex-screens.css`.

---

## STEP 6 - Apply & verify

```bash
# from repo root
ls web/assets/fonts/D-DIN.woff2            # STEP 0 must be done first
ls web/css/spacex.css web/css/spacex-dashboard.css web/css/spacex-screens.css

# offline check: no remaining network font/Tailwind references
grep -rn "fonts.googleapis\|cdn.tailwindcss\|fonts.gstatic" web/ || echo "OK: no network UI deps"

# install the Cesium bundle (still required - BUG-3) then run
./scripts/setup_cesium.sh
python -m server
# open http://127.0.0.1:5000/  -> black SpaceX entry, ENTER MISSION CONTROL reveals the globe
```

### Acceptance checklist (judge's eye)
- [ ] Entry screen is pure black, uppercase D-DIN headline anchored low, two outlined CTAs.
- [ ] Nav is thin, uppercase, wide letter-spacing; collapses to MENU under 760px.
- [ ] Buttons invert (white->black) on hover; **every** corner is square (no border-radius).
- [ ] Globe dashboard chrome is monochrome, but event rows + legend keep orange/yellow/teal risk colors.
- [ ] Landing page scrolls as full-screen sections with restrained fade-in.
- [ ] All 11 screens share the same nav/header/footer and dark mono theme.
- [ ] App fully renders with WiFi OFF (fonts + Cesium are local).

## Watch-outs
- **Font licensing:** D-DIN is free for commercial use, but it is a *substitute* - it reads SpaceX-like, not pixel-identical. Don't claim it's SpaceX's actual font.
- **Don't monochrome the globe data colors** - the colorblind-safe palette is a judging criterion; this guide deliberately preserves it.
- **Keep the HUD DOM** when editing `index.html` (the JS reads those element IDs).
- **Offline:** if you skip STEP 0 or the Cesium bundle (BUG-3), the page falls back to network and fails the WiFi-off demo.
- **Scope reality:** the 11 screens are mockups; the shell unifies their look, but they are not wired to live data and shouldn't be presented as if they were.
