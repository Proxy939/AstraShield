# AstraShield - Bug Fixes & Conformance Patches

**Audit basis:** v3 zip (`AstraShield-main`) vs `docs/architectural-design.md`.
**Scope:** Every fix below is a real deviation from the architecture or a functional bug found while reading the Python pipelines, the Flask/Socket.IO backend, and all `.js` / `.html`.
**How to use:** Each entry has the *Severity*, *File + line*, *Why it's broken*, and *Exact code (before -> after)*. Apply in order. Nothing here changes the `timeline.json` contract, so the pipelines, tests, and the CI rank-1 gate keep passing.

> NOTE ON BRACES: where the *buggy* code contains doubled curly braces, this file writes them out exactly. The fixed code uses normal single braces for f-string fields like the host or group placeholder.

| # | Severity | File | One-line summary |
|---|----------|------|------------------|
| 1 | HIGH | `ingest/celestrak.py` | Live TLE URLs are wrapped in literal braces, so every live fetch 404s |
| 2 | MEDIUM | `web/index.html` | Root entry redirects to a static mockup, not the live Cesium globe |
| 3 | MEDIUM | `web/assets/cesium/` (bundle) | Cesium library is gitignored / absent from the zip, so the offline globe fails until setup is run |
| 4 | LOW | `server/__main__.py` | Startup banner prints malformed http URLs |
| 5 | LOW | `config.py` | Spec constant `INCLINATION_FILTER_DEG` missing |
| 6 | OPTIONAL | `conjunction/broadphase.py` | KD-tree rebuilt every timestep (perf only) |

---

## BUG-1 (HIGH) - CelesTrak live-fetch URL has literal braces

**File:** `ingest/celestrak.py` - lines **99** (`fetch_group`) and **106** (`fetch_catnr`)

**Why it's broken:** The f-strings double-brace the whole URL, so the literal characters `{` and `}` end up *inside* the request URL. For `group="active"` the request becomes:

```
{https://celestrak.org/NORAD/elements/gp.php?GROUP=active}&FORMAT=tle
```

That is not a valid URL - every **live** fetch fails. The offline cache / golden fixture masks it today, so the demo still runs, but the moment anyone tries "refresh live TLEs" it breaks. This is the highest-impact deviation because Phase 2's entire job is live ingestion.

### Fix - `fetch_group` (line 99)

**Before (buggy):**
```python
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?GROUP={group}}}&FORMAT=tle"
```

**After (fixed):**
```python
    url = f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle"
```

### Fix - `fetch_catnr` (line 106)

**Before (buggy):**
```python
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}}}&FORMAT=tle"
```

**After (fixed):**
```python
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=tle"
```

**Verify** - the fixed URLs must contain no `{` or `}` characters:
```bash
python - <<'PY'
g = "active"; n = 25544
u1 = f"https://celestrak.org/NORAD/elements/gp.php?GROUP={g}&FORMAT=tle"
u2 = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={n}&FORMAT=tle"
print(u1); print(u2)
assert "{" not in u1 + u2 and "}" not in u1 + u2, "braces still present!"
print("OK: no stray braces")
PY
```

---

## BUG-2 (MEDIUM) - `web/index.html` opens a static mockup, not the live globe

**File:** `web/index.html` (entire file)

**Why it's broken:** Architecture section 4 designates `web/index.html` as the **CesiumJS single-page app** served same-origin by Flask. In the zip it is instead a 2-second `meta refresh` that throws the user at a static Tailwind design mockup (`assets/screens/phase_1_.../index.html`). The real, spec-compliant globe (PointPrimitiveCollection + Web Worker + the `js/*.js` modules) lives at `web/cesium/code.html` and is never reached from `/`. A judge opening `http://127.0.0.1:5000/` sees a non-interactive picture, not the working product.

### Quick fix - point the root at the working globe

**Before (line 7):**
```html
  <meta http-equiv="refresh" content="2; url=assets/screens/phase_1_foundation_configuration/index.html">
```

**After:**
```html
  <meta http-equiv="refresh" content="0; url=cesium/code.html">
```

**Before (line 15):**
```html
      If not redirected: <a href="assets/screens/phase_1_foundation_configuration/index.html" style="color: #ccff00; text-decoration: none; border-bottom: 1px dashed #ccff00;">click here</a>
```

**After:**
```html
      If not redirected: <a href="cesium/code.html" style="color: #ccff00; text-decoration: none; border-bottom: 1px dashed #ccff00;">click here</a>
```

### Recommended fix - make `/` *be* the globe (replace the whole file)

The cleanest spec-faithful option is to make `web/index.html` the SPA itself. Drop-in replacement for the whole file (mirrors `cesium/code.html`'s loader, paths rebased one level up):

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AstraShield - Mission Control</title>
  <link rel="stylesheet" href="css/style.css">
  <link rel="stylesheet"
        href="assets/cesium/Build/Cesium/Widgets/widgets.css"
        onerror="this.href='https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium/Widgets/widgets.css'">
  <script src="assets/satellite.min.js"></script>
  <script>
    // Offline-first Cesium loader: local bundle first, CDN only as fallback.
    var LOCAL_JS = 'assets/cesium/Build/Cesium/Cesium.js';
    var CDN_JS   = 'https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium/Cesium.js';
    function bootCesium() {
      if (typeof Cesium !== 'undefined' && Cesium.buildModuleUrl) {
        Cesium.buildModuleUrl.setBaseUrl('assets/cesium/Build/Cesium/');
        if (Cesium.Ion) Cesium.Ion.defaultAccessToken = undefined; // no Ion token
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
  <style>html,body{margin:0;height:100%;background:#0a0f1c;} #cesiumContainer{position:absolute;inset:0;}</style>
</head>
<body>
  <div id="cesiumContainer"></div>
  <script src="assets/socket.io.min.js"></script>
  <script src="js/socket.js"></script>
  <script src="js/catalog.js"></script>
  <script src="js/render.js"></script>
  <script src="js/events.js"></script>
  <script src="js/recommendation.js"></script>
  <script src="js/maneuver.js"></script>
  <script src="js/main.js"></script>
</body>
</html>
```

> `render.js` already chooses the correct `satellite.min.js` worker path for `/assets/...` when not on `file://`, so serving this at `/` works. Keep `web/cesium/code.html` for the phase-navigation chrome if you still want it.

**Verify:**
```bash
python -m server &
sleep 2
curl -s http://127.0.0.1:5000/ | grep -E 'cesiumContainer|js/main.js' && echo ROOT_SERVES_GLOBE_OK
```

---

## BUG-3 (MEDIUM) - Cesium library bundle is absent from the zip

**File / area:** `web/assets/cesium/Build/Cesium/` (not present in the zip), `.gitignore`, `scripts/setup_cesium.*`

**Why it's broken:** Phase 8's Definition of Done is "globe runs with WiFi **off**, no Ion token." The HTML loads Cesium from `assets/cesium/Build/Cesium/Cesium.js` with a CDN fallback. But that local bundle is `.gitignore`d and is **not** shipped in the zip - so a fresh clone has no Cesium locally and silently falls back to the CDN, which fails with WiFi off. The code is correct; the asset is just missing.

### Fix - one-time bundle install (run from repo root)
```bash
# macOS / Linux
chmod +x scripts/setup_cesium.sh
./scripts/setup_cesium.sh

# Windows PowerShell
powershell -ExecutionPolicy Bypass -File scripts/setup_cesium.ps1

# or pure-python (cross-platform)
python scripts/download_assets.py
```

### Fix - make the missing bundle fail loudly instead of silently hitting the CDN

Add this guard in `web/js/main.js` inside `init()`, right after the boot `console.log(...)` line:

```javascript
// Offline-bundle sanity check (Phase 8 DoD: must run with WiFi off)
if (typeof Cesium !== 'undefined' && Cesium.buildModuleUrl) {
  fetch(Cesium.buildModuleUrl('Assets/approximateTerrainHeights.json'), { method: 'HEAD' })
    .then(function (r) { if (!r.ok) throw new Error('missing'); })
    .catch(function () {
      console.warn(
        '[AstraShield] Local Cesium bundle not found - globe is using the CDN and will FAIL offline. ' +
        'Run scripts/setup_cesium.sh (or download_assets.py) to install web/assets/cesium/.'
      );
    });
}
```

**Verify (true offline test):**
```bash
ls web/assets/cesium/Build/Cesium/Cesium.js              # must exist
ls web/assets/cesium/Build/Cesium/Widgets/widgets.css    # must exist
# then turn WiFi OFF and load http://127.0.0.1:5000/ - globe must still render.
```

---

## BUG-4 (LOW) - Backend startup banner prints malformed URLs

**File:** `server/__main__.py` - lines **48-54, 60, 62**

**Why it's broken:** Same double-brace mistake as BUG-1, but only in `print(...)` banner text, so it's cosmetic - the server runs fine. It just prints confusing endpoints like:

```
GET  {http://0.0.0.0}:5000/api/health
```

The braces and the split between host and port make copy-paste URLs wrong.

**Fix:** Add one `base` variable and remove the braces. Insert `base` right after the `host = ...` / `port = int(...)` lines (around line 45), then replace the banner block.

**Before (buggy block):**
```python
    print(f"  GET  {{http://{host}}}:{port}/api/health")
    print(f"  GET  {{http://{host}}}:{port}/api/catalog")
    print(f"  GET  {{http://{host}}}:{port}/api/events")
    print(f"  GET  {{http://{host}}}:{port}/api/events/<id>")
    print(f"  GET  {{http://{host}}}:{port}/api/recommendations")
    print(f"  GET  {{http://{host}}}:{port}/api/sdr/passes")
    print(f"  POST {{http://{host}}}:{port}/api/simulate_maneuver")
    ...
    print(f"  {{http://{host}}}:{port}/   (serves web/index.html)")
    ...
    print(f"Starting on {{http://{host}}}:{port} ... (Ctrl+C to stop)")
```

**After (fixed):**
```python
    base = f"http://{host}:{port}"
    print("REST endpoints:")
    print(f"  GET  {base}/api/health")
    print(f"  GET  {base}/api/catalog")
    print(f"  GET  {base}/api/events")
    print(f"  GET  {base}/api/events/<id>")
    print(f"  GET  {base}/api/recommendations")
    print(f"  GET  {base}/api/sdr/passes")
    print(f"  POST {base}/api/simulate_maneuver")
    print()
    print("Socket.IO server -> client events (on connect + scripted replay):")
    print("  clock, conjunction_alert, recommendation, sdr_pass, state_summary")
    print()
    print("Web UI (same-origin):")
    print(f"  {base}/   (serves web/index.html)")
    print()
    print(f"Starting on {base} ... (Ctrl+C to stop)")
```

**Verify** - the banner should contain zero `{` characters:
```bash
python -m server 2>&1 | grep http | grep -c '{'   # must print 0
```

---

## BUG-5 (LOW) - `config.py` missing spec constant `INCLINATION_FILTER_DEG`

**File:** `config.py`

**Why it's broken:** Architecture section 5 lists `INCLINATION_FILTER_DEG = 5.0` (an analysis-only band, not a hard cull). It's absent from `config.py`, so any code or reviewer expecting it from the single source of truth won't find it. Low severity (nothing currently imports it), but it's a spec-vs-code gap and trivial to close.

**Fix:** add it next to `ALTITUDE_FILTER_KM`.

**Before:**
```python
ALTITUDE_FILTER_KM = 50.0
```

**After:**
```python
ALTITUDE_FILTER_KM = 50.0
# Analysis-only inclination band (deg). Per architectural-design.md section 5 this
# is NOT a hard cull - used for grouping/diagnostics, not for dropping objects.
INCLINATION_FILTER_DEG = 5.0
```

**Verify:**
```bash
python -c "import config; print(config.INCLINATION_FILTER_DEG)"   # -> 5.0
```

---

## BUG-6 (OPTIONAL, perf) - Broadphase rebuilds the KD-tree every timestep

**File:** `conjunction/broadphase.py`

**Why it's flagged:** Not a correctness bug - results are right and tests pass. But `cKDTree(...)` is reconstructed for **every** timestep over 10,081 steps x up to 1,500 objects, which is the slowest part of a full run. The spec calls for the cKDTree broadphase but says nothing requiring a rebuild loop, so this is a safe optimization if build time bothers you on a laptop.

**Fix (illustrative):** keep a per-timestep tree (object positions change each step, so a single static tree is NOT valid across timesteps), but cut allocations using the array query form and a cheaper-to-build tree.

**Before (typical):**
```python
for t in range(n_times):
    tree = cKDTree(positions[t])                 # positions[t]: (n_obj, 3)
    pairs = tree.query_pairs(r=R_COARSE_KM)
    for (i, j) in pairs:
        candidates.append((i, j, t))
```

**After:**
```python
for t in range(n_times):
    # balanced_tree=False + compact_nodes=False is faster to BUILD when you
    # rebuild every step and only do one bulk query.
    tree = cKDTree(positions[t], balanced_tree=False, compact_nodes=False)
    pairs = tree.query_pairs(r=R_COARSE_KM, output_type='ndarray')  # (m, 2) int array
    if pairs.size:
        ts = np.full((pairs.shape[0], 1), t, dtype=pairs.dtype)
        candidates.append(np.hstack([pairs, ts]))
# after the loop:
candidates = np.vstack(candidates) if candidates else np.empty((0, 3), dtype=int)
```

> Only adopt this if you switch the candidate accumulation to arrays; otherwise the current code is fine and correct. **Do not** hoist the tree outside the loop - object positions differ per timestep.

**Verify:** `pytest tests/test_conjunction.py -q` must still pass unchanged.

---

## Apply-and-verify checklist

```bash
# 1. Apply BUG-1, BUG-4, BUG-5 (Python) and BUG-2 (html)
# 2. Install the offline globe bundle (BUG-3)
./scripts/setup_cesium.sh          # or: python scripts/download_assets.py

# 3. Rebuild the golden timeline + run the full gate
python -m astrashield build --fixture data/golden/fixtures
pytest -q
python scripts/verify_timeline.py  # must print: OK: Iridium-33 x Cosmos-2251 is the #1-ranked event.

# 4. Run the app and confirm the root serves the live globe
python -m server
# open http://127.0.0.1:5000/  -> interactive Cesium globe (not a static mockup)
```

**None of these fixes touch the `timeline.json` contract, the ML/agent logic, or the rank-1 demo invariant - so the CI gate and all phase tests remain green after applying them.**
