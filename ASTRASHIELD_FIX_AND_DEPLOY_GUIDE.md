# AstraShield — Fix, Simulate & Deploy Guide

_A single playbook to (1) fix every remaining bug, (2) make the demo show **real data** (offline bundled **and** live CelesTrak), (3) prove the frontend and backend are truly connected, and (4) deploy it like a real SaaS on Render (+ optional Vercel)._

> Each item below gives you **(a) a copy‑paste PROMPT** you can hand to Cursor/Copilot, and **(b) the EXACT code** to paste yourself. No new zip required — apply these in place.

---

## 0. Read this first — why it "looks like nothing works"

Your project is in **much better shape than it feels**. I re-scanned the current files line-by-line and ran the checks:

- ✅ **All Python compiles** (`py_compile` clean across every module).
- ✅ **All JavaScript passes `node --check`** (the old `catalog.js` brace crash is gone).
- ✅ **`data/golden/timeline.json` is committed** — **1,500 catalog objects, 1,796 events, 1,796 recommendations, 30 SDR passes**. Top event is the real Iridium‑33 × Cosmos‑2251 pair at rank #1.
- ✅ Conjunction CPA window, object-type classification, and the maneuver error-handling bugs from the earlier audit are **already fixed**.

**So why does clicking a screen show "just a small box" / no globe / empty panels?**

Because the frontend is built to talk to the backend on the **same origin** (`fetch('/api/...')` and `io()` with no URL). If you open `web/index.html` directly (double-click → `file://`) or run only one half, then:

1. `fetch('/api/catalog')` fails (no server) →
2. it tries a relative `../../data/golden/timeline.json` (wrong path under `file://`) →
3. it falls back to **3 hard-coded stub satellites** → looks empty/broken.

**The fix is to always run the backend, which serves the API, the WebSocket, AND the static site together on one port.** That single command turns it into a working app:

```bash
# from the repo root
pip install -r requirements.txt
python -m server          # then open http://127.0.0.1:5000/
```

Everything below hardens this into a real, deployable SaaS.

---

## ⚠️ Critical watch-outs (read before you deploy)

These are the traps most likely to cost you time on demo day. Keep them in view.

1. **Vercel cannot host your backend.** Your Socket.IO server runs in `threading` mode with a long-lived background emitter thread — that needs a persistent process. Vercel's serverless functions have no always-on process and no native WebSocket server, so the backend will not run there. **Put the whole app on Render as one service (Part D, Option 1).** Treat Vercel as static-frontend-only (Option 2), or just for a marketing/landing page that links to the Render app.

2. **Don't let `timeline.json` get gitignored.** The deployed app reads `data/golden/timeline.json`; if it isn't committed, the live site shows an empty globe / stub data. Verify before pushing:
   ```bash
   git check-ignore data/golden/timeline.json   # must print NOTHING
   git add -f data/golden/timeline.json          # force-add if it was ignored
   ```

3. **The #1 event is force-pinned — be ready to explain it.** Iridium‑33 × Cosmos‑2251 (`evt-0001`) is a *real* pair, but the pipeline deterministically guarantees it at rank #1 for a reproducible narrative. If a judge asks “is this real?”, say: real catalog + real conjunction screening, with the canonical 2009 event pinned as the demo storyline. **A5** shows how to gate this behind `ASTRASHIELD_FORCE_GOLDEN` and label the event `synthetic: true` so it's fully honest.

4. **Set `ASTRASHIELD_SECRET_KEY` in production.** The code falls back to a dev-only insecure key for local convenience. In your Render env vars, set a real `ASTRASHIELD_SECRET_KEY` (the `render.yaml` in Part D auto-generates one) — never ship the dev fallback.

5. **Fastest path to a genuine live SaaS:** **A2** (bind `0.0.0.0:$PORT`) → **verify locally** (Part C) → **deploy on Render** (Part D, Option 1). Do these three in order before anything else; the rest is polish.

---

## PART A — Bug fixes

### Status legend
- 🔴 **Critical** — breaks runtime or deployment.
- 🟠 **High** — wrong behavior / live path broken.
- 🟡 **Medium** — correctness / honesty.
- 🟢 **Low** — cosmetic / cleanup.
- ✅ **Already fixed in your current zip** (listed so you don't redo them).

---

### A1 🟠 Live CelesTrak fetch URLs are wrapped in literal braces

**File:** `ingest/celestrak.py` (lines ~99 and ~106)

**Why it matters:** In an f‑string, `` and `` become literal `{` and `}`. So the URL becomes `{https://celestrak.org/NORAD/elements/gp.php?GROUP=active}&FORMAT=tle` — note the stray braces and `&FORMAT=tle` sitting **outside**. Any live fetch 404s. You don't see it today only because `_fetch_text()` reads the cached `.tle` files in `data/cache/` first. The moment the cache is missing (fresh clone, new group, or your "live path"), ingest breaks. **This is the bug that blocks the live data path.**

**PROMPT:**
> In `ingest/celestrak.py`, the `fetch_group` and `fetch_catnr` functions build CelesTrak URLs using f-strings that accidentally wrap the whole URL in literal `{}` braces (`f"{{https://...{group}}}&FORMAT=tle"`). Remove the doubled braces so the URL is a clean `https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle`. Do the same for the CATNR variant.

**EXACT CODE — replace these two lines:**

```python
# line ~99 (fetch_group) — BEFORE
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?GROUP={group}}}&FORMAT=tle"
```
```python
# line ~99 (fetch_group) — AFTER
    url = f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle"
```

```python
# line ~106 (fetch_catnr) — BEFORE
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}}}&FORMAT=tle"
```
```python
# line ~106 (fetch_catnr) — AFTER
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=tle"
```

---

### A2 🔴 Server binds to `127.0.0.1` and ignores `$PORT` — **breaks Render/any host**

**File:** `server/__main__.py` (line ~43, and `main(port=5000)`)

**Why it matters:** Hosting platforms (Render, Railway, Fly, etc.) route traffic to your app on a port they inject via the `PORT` env var, and your process **must bind `0.0.0.0`** (not loopback). Right now `host = "127.0.0.1"` and the port only comes from a CLI arg, so a deployed instance is unreachable → Render shows "no open ports" / 502. This is the single biggest deploy blocker.

**PROMPT:**
> In `server/__main__.py`, make the server honor the `HOST` and `PORT` environment variables. Default to `0.0.0.0` for host and read `PORT` (fall back to the passed `port`/5000). Bind to that host/port in `socketio.run`. Keep `allow_unsafe_werkzeug=True` for the demo.

**EXACT CODE — at the top of `main()`, replace:**

```python
# BEFORE
    app, socketio = create_app()

    host = "127.0.0.1"
```
```python
# AFTER
    import os
    app, socketio = create_app()

    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", port))
```

> `0.0.0.0` listens on all interfaces (required by hosts). Locally you still open `http://127.0.0.1:5000/` — that keeps working.

---

### A3 🟢 Startup banner prints literal `{http://127.0.0.1}` braces

**File:** `server/__main__.py` (lines ~46–60)

**Why it matters:** Same f-string brace bug as A1, but only cosmetic — the banner prints `GET  {http://127.0.0.1}:5000/api/health`. Harmless, but it looks broken in a demo/screenshare.

**PROMPT:**
> In `server/__main__.py`, the startup banner f-strings wrap the host in literal braces like `{{http://{host}}}`. Fix every banner line so it prints a clean `http://{host}:{port}/...` URL.

**EXACT CODE — replace the banner block (lines ~45–60):**

```python
# AFTER (clean URLs)
    print("REST endpoints:")
    print(f"  GET  http://{host}:{port}/api/health")
    print(f"  GET  http://{host}:{port}/api/catalog")
    print(f"  GET  http://{host}:{port}/api/events")
    print(f"  GET  http://{host}:{port}/api/events/<id>")
    print(f"  GET  http://{host}:{port}/api/recommendations")
    print(f"  GET  http://{host}:{port}/api/sdr/passes")
    print(f"  POST http://{host}:{port}/api/simulate_maneuver")
    print()
    print("Socket.IO server -> client events (on connect + scripted replay):")
    print("  clock, conjunction_alert, recommendation, sdr_pass, state_summary")
    print()
    print("Web UI (same-origin):")
    print(f"  http://{host}:{port}/   (serves web/index.html)")
    print()
    print(f"Starting on http://{host}:{port} ... (Ctrl+C to stop)")
    print("=" * 60)
```

---

### A4 🟠 Frontend assumes same-origin — needed for a Vercel↔Render split

**Files:** `web/js/catalog.js`, `events.js`, `recommendation.js`, `maneuver.js`, `main.js`, `socket.js`

**Why it matters:** Every data call is hard-wired to the **current origin** (`fetch('/api/catalog')`, `io()`). That's perfect when Flask serves the site (recommended — see Part D Option 1). But if you put the **frontend on Vercel** and the **backend on Render**, the browser will call `https://your-frontend.vercel.app/api/...` (which doesn't exist) instead of the Render backend. You need a single, configurable API base.

**PROMPT:**
> Add a new file `web/js/config.js` that defines `window.AstraShield.config.apiBase` (empty string = same origin) and a helper `window.AstraShield.apiUrl(path)`. Read the base from `window.ASTRA_API_BASE` or a `<meta name="astra-api-base">` tag, else default to same-origin. Load this script BEFORE all other `web/js/*.js` in every HTML page. Then replace every `fetch('/api/...')` with `fetch(Astra.apiUrl('/api/...'))` and change the Socket.IO connect from `io({...})` to `io(Astra.config.apiBase || undefined, {...})`.

**EXACT CODE — create `web/js/config.js`:**

```javascript
/**
 * web/js/config.js
 * Central runtime config. Load this FIRST (before catalog.js, socket.js, etc.).
 *
 * apiBase = '' (empty) => same-origin (Flask serves the site). RECOMMENDED.
 * For a split deploy (frontend on Vercel, backend on Render), set the full
 * backend origin via either:
 *   <meta name="astra-api-base" content="https://astrashield-api.onrender.com">
 *   or  <script>window.ASTRA_API_BASE = 'https://astrashield-api.onrender.com'</script>
 */
(function () {
  'use strict';
  const Astra = window.AstraShield || (window.AstraShield = {});
  const meta = document.querySelector('meta[name="astra-api-base"]');
  const raw = (window.ASTRA_API_BASE || (meta && meta.content) || '').trim();
  const base = raw.replace(/\/+$/, ''); // strip trailing slash
  Astra.config = Object.assign({}, Astra.config, { apiBase: base });
  Astra.apiUrl = function (path) {
    if (!path.startsWith('/')) path = '/' + path;
    return Astra.config.apiBase + path;
  };
})();
```

**EXACT CODE — add this as the FIRST script tag in `web/index.html` (and `web/landing/index.html`, and any `assets/screens/phase_*` pages), before the other `js/*.js` includes:**

```html
<!-- For same-origin (Flask serving the site) you can omit the meta line entirely. -->
<!-- For split deploy, uncomment and point at your backend: -->
<!-- <meta name="astra-api-base" content="https://astrashield-api.onrender.com"> -->
<script src="js/config.js"></script>
```

**EXACT CODE — patch each call site:**

`web/js/catalog.js` (line ~24):
```javascript
// BEFORE
      const res = await fetch('/api/catalog', { cache: 'no-store' });
// AFTER
      const res = await fetch(Astra.apiUrl('/api/catalog'), { cache: 'no-store' });
```

`web/js/events.js` (line ~118):
```javascript
// BEFORE
    fetch('/api/events', { cache: 'no-store' })
// AFTER
    fetch(Astra.apiUrl('/api/events'), { cache: 'no-store' })
```

`web/js/recommendation.js` (line ~117):
```javascript
// BEFORE
    fetch('/api/recommendations', { cache: 'no-store' })
// AFTER
    fetch(Astra.apiUrl('/api/recommendations'), { cache: 'no-store' })
```

`web/js/maneuver.js` (line ~39):
```javascript
// BEFORE
      const res = await fetch('/api/simulate_maneuver', {
// AFTER
      const res = await fetch(Astra.apiUrl('/api/simulate_maneuver'), {
```

`web/js/main.js` (line ~241, the SDR fetch):
```javascript
// BEFORE
        fetch('/api/sdr/passes', { cache: 'no-store' })
// AFTER
        fetch(Astra.apiUrl('/api/sdr/passes'), { cache: 'no-store' })
```

`web/js/socket.js` (line ~40):
```javascript
// BEFORE
      socket = io({ transports: ['websocket', 'polling'] });
// AFTER
      socket = io(Astra.config.apiBase || undefined, { transports: ['websocket', 'polling'] });
```

> If you use **Option 1 (single service on Render)** you can skip the patching entirely — same-origin already works. Do A4 only if you want the Vercel split.

---

### A5 🟡 Demo-honesty: the golden Iridium–Cosmos event is force-injected

**File:** `astrashield/pipeline.py` (`_ensure_golden_iridium_cosmos_event`, lines ~259–322)

**Why it matters:** This is **not a crash bug** — your pipeline really does compute 1,796 events. But after Phase 4/5 it *guarantees* the Iridium‑33 × Cosmos‑2251 pair exists and is force-ranked **#1** (injecting a deterministic `evt-0001` stub with `miss=0.42 km, Pc=3.2e-4` if the real propagation didn't produce a sub‑5 km CPA in the window). For a hackathon narrative this is fine and common — **but be ready to explain it** if a judge asks "is this real?" The honest framing: _"Real catalog + real conjunction screening; the canonical 2009 Iridium‑Cosmos event is pinned as the guaranteed demo storyline so the narrative is reproducible."_

**PROMPT (optional, to make it fully honest):**
> In `astrashield/pipeline.py`, gate `_ensure_golden_iridium_cosmos_event()` behind an env flag `ASTRASHIELD_FORCE_GOLDEN` (default true for fixture/demo). When false, do not inject or re-rank the stub; let the real computed events stand. Add a `"synthetic": true` marker to the injected stub so the UI/API can label it.

**EXACT CODE — at the start of `_ensure_golden_iridium_cosmos_event()`:**
```python
def _ensure_golden_iridium_cosmos_event() -> None:
    import os
    if os.environ.get("ASTRASHIELD_FORCE_GOLDEN", "1") not in ("1", "true", "True"):
        return  # honest mode: keep only really-computed events
    ...
```
**And tag the stub** (inside the `stub` dict, line ~280):
```python
            "rank": 1,
            "synthetic": True,   # <-- add: lets UI/API label the pinned demo event
```

---

### A6 🟢 Optional cleanups (low risk, nice for code review)

| # | File | Issue | Fix |
|---|------|-------|-----|
| a | `agent/maneuver.py` (~line 84) | `rescreened = rescreen(...)` computed but never used (dead "defensive" call) | delete the unused line, or actually return/log it |
| b | `agent/tools.py` + `agent/maneuver.py` | maneuver-object selection heuristic is duplicated in `_select_maneuver_object` and `choose_maneuver_object_id` (drift risk) | extract one shared helper and call it from both |
| c | `server/app.py` (~line 111) | catch-all `/<path:path>` static route + dev `SECRET_KEY` fallback | fine for demo; for prod set `ASTRASHIELD_SECRET_KEY` env (already supported) and keep the `api/` guard (already present) |
| d | `conjunction/broadphase.py` | rebuilds a cKDTree every timestep | acceptable for 1,500 objects; optimize only if build time hurts |

**PROMPT (for a–b):**
> In `agent/maneuver.py` remove the unused `rescreened = rescreen(...)` assignment. Then extract the duplicated maneuver-object selection logic from `agent/tools.py::_select_maneuver_object` and `agent/maneuver.py::choose_maneuver_object_id` into a single shared function and call it from both.

---

### A7 ✅ Already fixed in your current zip (do NOT redo)

- `web/js/catalog.js` brace/syntax crash — **gone** (JS parses clean).
- `conjunction/refine.py` CPA window — now `-dt <= t_star <= dt` (catches the backward half-step). ✅
- `ingest/celestrak._classify_object_type` — now returns `"UNKNOWN"`. ✅
- Altitude band — now `[350, 850] km`, so Iridium/Cosmos (~780 km) and their debris are **included**. ✅
- `server/api.py` `simulate_maneuver` worker — now catches all exceptions. ✅
- `ml/score.py` ranking — uses `kind="stable"`. ✅
- `ml/baseline_pc.py` — now actually uses `rel_velocity` (`v_factor`) and `object_size` (hard-body scaling), so SHAP features carry signal. ✅
- `web/js/render.js` orbit-period fallback — now `2*Math.PI/90` (rad/min), correct. ✅
- `requirements.txt` — now pins the full socket stack (`python-socketio`, `python-engineio`, `simple-websocket`). ✅

---

## PART B — Demo data: offline (bundled) **and** live

You asked for **both**. Here's exactly how each works.

### B1 Offline / bundled (this already works — it's your safety net)

`data/golden/timeline.json` is **committed** with 1,500 objects + 1,796 events + recommendations + SDR passes. The backend reads this file (read-only) and serves it. **No internet, no `sgp4`, no `xgboost` needed at runtime.** This is what you demo on stage and what you deploy.

```bash
pip install flask flask-socketio python-socketio python-engineio simple-websocket
python -m server
# open http://127.0.0.1:5000/  -> globe + 1,500 sats + ranked alerts + recs
```

> **Critical for deploy:** make sure `data/golden/timeline.json` is committed to git and NOT ignored. Verify:
> ```bash
> git check-ignore data/golden/timeline.json   # should print NOTHING
> git add -f data/golden/timeline.json          # force-add if needed
> ```

### B2 Live path (regenerate real data from CelesTrak)

After applying **A1** (URL fix), you can rebuild the timeline from real TLEs. This needs the science stack and internet:

```bash
pip install -r requirements.txt          # sgp4, numpy, scipy, xgboost, scikit-learn, pandas...
python -m astrashield build              # full pipeline: ingest -> propagate -> conjunction -> ml -> agent
# writes a fresh data/golden/timeline.json
python -m astrashield verify             # validation gates
python -m server                         # serve the freshly built data
```

- **Offline-but-real:** your `data/cache/*.tle` already contains real Active + Iridium/Cosmos/Fengyun debris + OneWeb TLEs, so `python -m astrashield build` will run on **cached real data even without internet** (the A1 fix only matters when the cache is absent or you want fresh elements).
- **Tiny/deterministic (CI):** `python -m astrashield build --fixture data/golden/fixtures` uses the 3-object Iridium/Cosmos/ISS golden set.
- **Python version:** the science stack pins `numpy==1.26.4` / `scipy==1.13.1`, which need **Python 3.11 or 3.12** (not 3.13). Use a 3.12 venv for the build step. (The runtime server doesn't need numpy, so deploy can differ — see Part D.)

### B3 Recommended demo strategy (best of both)

1. **Commit** a freshly built `timeline.json` (run B2 once locally on Python 3.12).
2. **Deploy** the server that just *reads* that file (no heavy deps at runtime) — Part D.
3. Keep the **live `astrashield build`** documented in your README as "refresh data" so judges see it's real, not faked.

---

## PART C — Prove the frontend & backend are connected

The wiring already exists; here's the contract and how to verify it end-to-end.

**The contract (already implemented):**

| Frontend (`web/js`) | → calls → | Backend (`server`) | reads |
|---|---|---|---|
| `catalog.js` | `GET /api/catalog` | `api.py::api_catalog` | `timeline.json.catalog` |
| `events.js` | `GET /api/events` | `api.py::api_events` | `timeline.json.events` |
| `recommendation.js` | `GET /api/recommendations` | `api.py::api_recommendations` | recommendations |
| `main.js` | `GET /api/sdr/passes` | `api.py::api_sdr_passes` | sdr_passes |
| `maneuver.js` | `POST /api/simulate_maneuver` | `api.py` async worker | → emits `recommendation` over Socket.IO |
| `socket.js` | `io()` WebSocket | `realtime.py` | pushes `clock`, `conjunction_alert`, `recommendation`, `sdr_pass`, `state_summary` |

**Verify in ~60 seconds:**

```bash
python -m server
# Terminal 2:
curl -s http://127.0.0.1:5000/api/health      | head
curl -s http://127.0.0.1:5000/api/catalog     | python3 -c "import sys,json;print('catalog objects:',len(json.load(sys.stdin)))"
curl -s http://127.0.0.1:5000/api/events       | python3 -c "import sys,json;d=json.load(sys.stdin);print('events:',len(d),'top:',d[0]['event_id'])"
```

Expected: `catalog objects: 1500`, `events: 1796`, `top: evt-0001`.

Then open `http://127.0.0.1:5000/` and check the browser console:
- `[catalog] loaded 1500 objects` (NOT the 3 embedded stubs),
- `[socket] connected <id>`,
- panels populate, globe renders.

If you see only 3 objects or `devStub`/`embedded` in the console, the page was opened on the wrong origin (not through the backend).

---

## PART D — Deploy it like a real SaaS

### The architectural reality (read before choosing)

Your backend is **Flask + Flask‑SocketIO in `threading` mode** with a long-lived background emitter thread. That needs a **persistent server process** — which **Vercel's serverless functions can't host** (no always-on process, no native WebSocket server). So:

- ✅ **Render** (or Railway/Fly) = the right home for the whole app.
- ⚠️ **Vercel** = great for a *static* frontend only. It cannot run the Socket.IO backend.

**→ Recommended: Option 1 (single service on Render).** It's the simplest, avoids CORS entirely, and is genuinely "real SaaS." Use Option 2 only if you specifically want the marketing/landing page on Vercel.

---

### Option 1 (RECOMMENDED) — One Render Web Service serves everything

Flask already serves the static site **and** the API **and** the WebSocket on one origin. One deploy, one URL, zero CORS.

**Files to add at repo root:**

**`runtime.txt`** (pin Python so wheels resolve; the runtime server is light, but keep 3.12 for consistency):
```
python-3.12.7
```

**`Procfile`** (start command):
```
web: python -m server
```

**`render.yaml`** (infra-as-code, optional but clean):
```yaml
services:
  - type: web
    name: astrashield
    runtime: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: python -m server
    envVars:
      - key: ASTRASHIELD_SECRET_KEY
        generateValue: true
      - key: ASTRASHIELD_FORCE_GOLDEN
        value: "1"
      - key: PYTHON_VERSION
        value: "3.12.7"
```

**Render dashboard settings (if not using `render.yaml`):**
- Environment: **Python 3**
- Build Command: `pip install -r requirements.txt`
- Start Command: `python -m server`
- After **A2**, the server binds `0.0.0.0:$PORT` automatically. ✅

**Lighten the runtime build (optional but recommended):** the server only needs Flask + the socket stack to *read* `timeline.json`. You can deploy without `sgp4/xgboost/scipy/numpy` to speed up builds and dodge native-wheel pain. Create a **`requirements-server.txt`**:
```
flask==3.0.3
flask-socketio==5.3.6
python-socketio==5.11.4
python-engineio==4.10.1
simple-websocket>=0.10.1
gunicorn==21.2.0
```
and set Build Command to `pip install -r requirements-server.txt`. (Keep the full `requirements.txt` for the local `astrashield build` step.)

> **Gunicorn note (only if you don't use `python -m server`):** with `async_mode='threading'` you must run a **single worker with threads**, e.g.
> `gunicorn --worker-class gthread --threads 100 -w 1 wsgi:app`
> and add a `wsgi.py` exposing `app`. WebSockets degrade gracefully to long‑polling under gthread, which is fine for the demo. For a hackathon, the simplest reliable start command is just **`python -m server`** (with `allow_unsafe_werkzeug=True`, already set).

**Optional `wsgi.py`** (only needed for the gunicorn route):
```python
# wsgi.py — gunicorn entrypoint (single worker, threads)
from server.app import create_app
app, socketio = create_app()
# gunicorn --worker-class gthread --threads 100 -w 1 wsgi:app
```

Your live app: `https://astrashield.onrender.com/` → globe, alerts, recommendations, live socket. That's the SaaS.

---

### Option 2 — Split: frontend on Vercel + backend on Render

Only if you want a Vercel-hosted frontend. Requires **A4** (API base config) + CORS (already `cors_allowed_origins="*"` in `realtime.py`).

1. Deploy the backend on Render exactly as Option 1 → note its URL, e.g. `https://astrashield-api.onrender.com`.
2. In the frontend, set the API base (from A4) — add to `web/index.html` head:
   ```html
   <meta name="astra-api-base" content="https://astrashield-api.onrender.com">
   <script src="js/config.js"></script>
   ```
3. Deploy the `web/` folder to Vercel as a static site.

**`vercel.json`** (place at the directory you point Vercel at — typically `web/`):
```json
{
  "version": 2,
  "buildCommand": null,
  "outputDirectory": ".",
  "rewrites": [
    { "source": "/", "destination": "/index.html" }
  ]
}
```

> Trade-off: two origins, CORS surface, and a cold-start hop. For judging, Option 1 is cleaner. A nice middle ground: **landing page on Vercel** (static marketing) with a "Launch App" button linking to the Render app.

---

### Deploy preflight checklist

- [ ] A2 applied (binds `0.0.0.0:$PORT`).
- [ ] `data/golden/timeline.json` committed (`git check-ignore` prints nothing).
- [ ] `runtime.txt` = `python-3.12.7`.
- [ ] `Procfile` / start command = `python -m server`.
- [ ] `ASTRASHIELD_SECRET_KEY` set in env (don't ship the dev fallback).
- [ ] Open the deployed `/api/health` → returns `status: ok` + counts.
- [ ] Open `/` → console shows `loaded 1500 objects` + `[socket] connected`.

---

## PART E — One-shot local verification script

Save as `scripts/smoke_test.sh` and run after applying fixes:

```bash
#!/usr/bin/env bash
set -e
echo "== compile checks =="
python3 -m py_compile $(find . -name '*.py' ! -path './web/*')
for f in web/js/*.js; do node --check "$f"; done
echo "== boot server =="
python -m server &  SRV=$!
sleep 4
echo "== api checks =="
curl -fs http://127.0.0.1:5000/api/health  >/dev/null && echo "health OK"
N=$(curl -fs http://127.0.0.1:5000/api/catalog | python3 -c "import sys,json;print(len(json.load(sys.stdin)))")
echo "catalog objects: $N"
E=$(curl -fs http://127.0.0.1:5000/api/events | python3 -c "import sys,json;print(len(json.load(sys.stdin)))")
echo "events: $E"
kill $SRV
echo "== done =="
```

Expected: `health OK`, `catalog objects: 1500`, `events: 1796`.

---

## Summary — priority order

1. **A2** (bind `0.0.0.0:$PORT`) — without it, no deploy works. 🔴
2. **Part B1 + Part C** — confirm `python -m server` shows real data locally (it should already). ✅
3. **A1** (CelesTrak URLs) — unlocks the live data path. 🟠
4. **Part D Option 1** — ship it on Render as one service. 🚀
5. **A3 / A5 / A6** — polish + demo honesty. 🟡🟢
6. **A4 + Part D Option 2** — only if you want the Vercel split.

The headline: **your app already works and already has 1,500 real objects + 1,796 events** — it just has to be run through the backend. Fix the host binding (A2), commit the timeline, and deploy on Render as a single service, and you have a genuine, live SaaS.
