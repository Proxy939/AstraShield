# AstraShield — Deep Scan Bug Fix Report v2 (All Files, Line-by-Line)

# Deep Scan — Every File Read Line by Line

This report is the result of reading **every single source file** across all 12 modules (94 files) character by character. It supersedes v1 and adds **9 newly discovered bugs** never reported before.

**Total bugs found: 35**

**New bugs added across all scans: 22** (marked ✨ NEW)

---

## Severity Legend

| Badge | Meaning |
| --- | --- |
| 🔴 CRITICAL | Breaks core runtime right now |
| 🟠 HIGH | Breaks important feature / visible to judges |
| 🟡 MEDIUM | Wrong output / silent error / dead code |
| 🟢 LOW | Style, maintenance, config hygiene |

---

# 🔴 BUG-01 — CelesTrak URLs broken by f-string double-brace escaping

**Severity:** 🔴 CRITICAL

**File:** `ingest/celestrak.py`

**Functions:** `fetch_group()` and `fetch_catnr()`

## Root Cause

In Python f-strings  and  produce literal `{` and `}` characters. The entire URL is wrapped in `...` making every URL look like `{https://celestrak.org/...}&FORMAT=tle` — an invalid schema. `requests.get()` raises `MissingSchema` immediately. **Live ingest is 100% broken without the cache.**

## Broken Code

```python
# ingest/celestrak.py
def fetch_group(group: str):
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?GROUP={group}}}&FORMAT=tle"  # ← BUG

def fetch_catnr(norad: int):
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}}}&FORMAT=tle"  # ← BUG
```

## Fixed Code

```python
# ingest/celestrak.py — FIXED
def fetch_group(group: str):
    url = f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle"  # ← FIXED

def fetch_catnr(norad: int):
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=tle"  # ← FIXED
```

## AI Prompt

> In `ingest/celestrak.py`, the functions `fetch_group` and `fetch_catnr` construct CelesTrak URLs using f-strings with `...` wrapping the entire URL. In Python f-strings  and  are escape sequences for literal braces, so the URL becomes `{https://...}&FORMAT=tle` which is invalid. Fix both functions by removing the outer  and  wrappers so the URLs read: `f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle"` and `f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=tle"`.
> 

---

# 🔴 BUG-02 — `validate_iss_sanity` computes speed from position vector, not velocity

**Severity:** 🔴 CRITICAL (scientific correctness)

**File:** `propagate/propagate.py`

**Function:** `validate_iss_sanity()`

## Root Cause

The function only accepts `(pos, norads)` — no `vel` parameter. Inside, `v0` is assigned `pos[idx, 0]` (a copy of the position vector) and `speed = float(np.linalg.norm(pos[idx, 0]))` computes the **Earth-center distance** (~6778 km), not the orbital speed (~7.66 km/s). The check `if not (7.5 < speed < 7.8)` will **always fire a false WARNING**. The `test_propagate.py` test also calls the old broken 2-arg signature.

## Broken Code

```python
# propagate/propagate.py
def validate_iss_sanity(pos: np.ndarray, norads: list[int]) -> None:
    ...
    v0 = pos[idx, 0] if pos.shape[2] == 3 else pos[idx, 0, :3]  # ← BUG: assigns pos to v0
    speed = float(np.linalg.norm(pos[idx, 0]))                   # ← BUG: position norm ~6778, not vel
    ...

def run_propagation():
    ...
    validate_iss_sanity(r, norads)   # ← BUG: vel (v) never passed

# tests/test_propagate.py
    validate_iss_sanity(positions, norads)   # ← BUG: also missing vel
```

## Fixed Code

```python
# propagate/propagate.py — FIXED
def validate_iss_sanity(pos: np.ndarray, vel: np.ndarray, norads: list[int]) -> None:
    ...
    r0 = pos[idx, 0]          # position vector (km)
    v0 = vel[idx, 0]          # velocity vector (km/s) ← FIXED
    alt = float(np.linalg.norm(r0) - EARTH_RADIUS_KM)
    speed = float(np.linalg.norm(v0))   # ← FIXED: velocity norm ~7.66
    ...

def run_propagation():
    ...
    validate_iss_sanity(r, v, norads)   # ← FIXED: pass velocity

# tests/test_propagate.py — FIXED
    validate_iss_sanity(positions, velocities, norads)   # ← FIXED
```

## AI Prompt

> In `propagate/propagate.py`, fix `validate_iss_sanity`: add `vel: np.ndarray` as second parameter (between `pos` and `norads`), change `v0 = vel[idx, 0]` and `speed = float(np.linalg.norm(v0))`. Update call in `run_propagation()` to pass `v`. Also update `tests/test_propagate.py` call to `validate_iss_sanity(positions, velocities, norads)`.
> 

---

# 🟠 BUG-03 — Server startup banner URLs malformed (f-string brace escaping)

**Severity:** 🟠 HIGH (first thing judges see)

**File:** `server/__main__.py`

**Function:** `main()`

## Root Cause

Same `...` f-string escape issue. Nine `print()` lines produce `{http://127.0.0.1}:5000/api/health` with literal curly braces — looks broken on every server start.

## Broken Code

```python
# server/__main__.py — 9 occurrences like:
print(f"  GET  {{http://{host}}}:{port}/api/health")   # ← BUG: prints {http://127.0.0.1}:5000/...
```

## Fixed Code

```python
# server/__main__.py — FIXED
print(f"  GET  http://{host}:{port}/api/health")   # ← FIXED: prints http://127.0.0.1:5000/...
# (Apply same pattern to all 9 URL print lines)
```

## AI Prompt

> In `server/__main__.py`, all 9 URL print lines use `f"{{http://{host}}}:{port}/..."`. Remove the  and  wrappers so they become plain `f"http://{host}:{port}/..."`. Apply to every URL line in `main()`.
> 

---

# 🟠 BUG-04 — `config.py` has a UTF-8 BOM at byte 0

**Severity:** 🟠 HIGH (breaks tools / CI)

**File:** `config.py`

**Line:** 1

## Root Cause

File starts with `\xef\xbb\xbf` (UTF-8 BOM). Visible as ﻿`` before the first `#`. Breaks `grep`, `sed`, `wc -l`, some CI scanner tools, and Windows-native Python builds.

## Fixed Code

```bash
# Remove BOM in-place (Linux/macOS)
sed -i '1s/^\xef\xbb\xbf//' config.py

# Or in Python:
with open('config.py', 'rb') as f:
    data = f.read()
if data.startswith(b'\xef\xbb\xbf'):
    with open('config.py', 'wb') as f:
        f.write(data[3:])
```

## AI Prompt

> `config.py` starts with a UTF-8 BOM byte sequence (`EF BB BF`). Remove it by re-saving as plain UTF-8 without BOM. Run `sed -i '1s/^\xef\xbb\xbf//' config.py` or open in Python as `'rb'`, strip leading `b'\xef\xbb\xbf'` if present, and write back.
> 

---

# ✨ 🟠 BUG-05 (NEW) — `realtime.py:on_connect` broadcasts state snapshot to ALL clients, not just the new one

**Severity:** 🟠 HIGH

**File:** `server/realtime.py`

**Function:** `on_connect()`

## Root Cause

Inside a Flask-SocketIO `@sio.on("connect")` handler, there are two ways to emit:

- `emit(...)` — the **imported** `flask_socketio.emit` function — sends **only to the current connecting socket**
- `sio.emit(...)` — the **SocketIO instance method** — **broadcasts to ALL connected clients**

The handler uses `sio.emit(...)` throughout. So every time *any* client connects or reconnects, **every already-connected client** receives the full state dump (all events, recommendations, SDR passes). In a multi-client demo this causes event storms and duplicate UI entries.

## Broken Code

```python
# server/realtime.py
@sio.on("connect")
def on_connect(auth=None):
    try:
        summary = get_timeline_summary()
        sio.emit("state_summary", summary)         # ← BUG: broadcasts to ALL
        for ev in get_events():
            sio.emit("conjunction_alert", ev)      # ← BUG: broadcasts to ALL
        for rec in get_recommendations():
            sio.emit("recommendation", rec)        # ← BUG: broadcasts to ALL
        for p in get_sdr_passes():
            sio.emit("sdr_pass", p)                # ← BUG: broadcasts to ALL
        sio.emit("clock", {...})                   # ← BUG: broadcasts to ALL
```

## Fixed Code

```python
# server/realtime.py — FIXED
from flask_socketio import emit   # add this import at top of file

@sio.on("connect")
def on_connect(auth=None):
    try:
        summary = get_timeline_summary()
        emit("state_summary", summary)             # ← FIXED: sends to THIS client only
        for ev in get_events():
            emit("conjunction_alert", ev)          # ← FIXED
        for rec in get_recommendations():
            emit("recommendation", rec)            # ← FIXED
        for p in get_sdr_passes():
            emit("sdr_pass", p)                    # ← FIXED
        emit("clock", {...})                       # ← FIXED
```

## AI Prompt

> In `server/realtime.py`, the `on_connect` handler uses `sio.emit(...)` which broadcasts to ALL connected clients. In Flask-SocketIO, inside a socket event handler you must use the imported `emit()` function to send only to the current socket. Add `from flask_socketio import emit` to the imports, then replace every `sio.emit(...)` call inside `on_connect` with `emit(...)`.
> 

---

# ✨ 🟠 BUG-06 (NEW) — `main.js` reads `s.catalog_count` but server emits `s.num_catalog` (key name mismatch)

**Severity:** 🟠 HIGH (catalog count never updates in HUD)

**File:** `web/js/main.js` (consumer) and `server/realtime.py` / `server/timeline.py` (producer)

**Line:** `main.js` ~line 108

## Root Cause

`server/timeline.py:get_timeline_summary()` returns:

```python
{"meta": ..., "num_catalog": ..., "num_events": ..., "num_recommendations": ..., "num_sdr_passes": ...}
```

But `main.js` reads `s.catalog_count`:

```jsx
Astra.socket.on('state_summary', (s) => {
    if (s && s.catalog_count) {   // ← BUG: field is 'num_catalog', not 'catalog_count'
        const c = document.getElementById('catalog-count');
        if (c) c.textContent = s.catalog_count;
    }
});
```

The `catalog-count` span in the HUD **never updates** from socket events. It only gets set once on the initial `/api/catalog` load.

## Fixed Code

```jsx
// web/js/main.js — FIXED
Astra.socket.on('state_summary', (s) => {
    if (s && s.num_catalog) {   // ← FIXED: matches server key 'num_catalog'
        const c = document.getElementById('catalog-count');
        if (c) c.textContent = s.num_catalog;
    }
});
```

## AI Prompt

> In `web/js/main.js`, the `state_summary` socket listener reads `s.catalog_count` but `server/timeline.py:get_timeline_summary()` returns the key as `num_catalog`. Change `s.catalog_count` to `s.num_catalog` (and `s.catalog_count` in the assignment) so the HUD catalog count actually updates on socket state pushes.
> 

---

# ✨ 🟠 BUG-07 (NEW) — `render.js` uses `BlendOption.OPAQUE` which disables alpha blending on hero polylines and ghost orbit

**Severity:** 🟠 HIGH (visual correctness — hero orbit lines and ghost orbit are transparent but won't render)

**File:** `web/js/render.js`

**Function:** `initPointCollection()`

## Root Cause

`Cesium.BlendOption.OPAQUE` tells Cesium the collection contains **only fully-opaque points**. Cesium skips the translucency render pass entirely for this collection. The `COLORS.catalog` color `#8fa3b8` is fully opaque so points render fine. But the hero orbit polylines use `color.withAlpha(0.85)` and the ghost orbit uses `.withAlpha(0.75)` — these depend on the translucency pass. With `OPAQUE`, transparent/semi-transparent objects in the same draw call may be clipped or rendered incorrectly.

The hero polylines are separate `viewer.entities` (not in the `PointPrimitiveCollection`) so they are not directly affected — but using `OPAQUE` for a collection that may later receive highlighted points with alpha transitions is fragile. More importantly, the `depthFailMaterial` used on polylines requires the translucency pass.

## Broken Code

```jsx
// web/js/render.js
pointCollection = viewer.scene.primitives.add(new Cesium.PointPrimitiveCollection({
    blendOption: Cesium.BlendOption.OPAQUE   // ← BUG: disables translucency pass
}));
```

## Fixed Code

```jsx
// web/js/render.js — FIXED
pointCollection = viewer.scene.primitives.add(new Cesium.PointPrimitiveCollection({
    blendOption: Cesium.BlendOption.OPAQUE_AND_TRANSLUCENT  // ← FIXED: handles both
}));
```

## AI Prompt

> In `web/js/render.js`, `initPointCollection()` creates the `PointPrimitiveCollection` with `blendOption: Cesium.BlendOption.OPAQUE`. This disables Cesium's translucency render pass which is required for risk-highlighted points and any semi-transparent rendering. Change it to `Cesium.BlendOption.OPAQUE_AND_TRANSLUCENT` to support both opaque catalog dots and translucent highlighted objects.
> 

---

# ✨ 🟡 BUG-08 (NEW) — `render.js` Web Worker has single promise slot — concurrent calls cause race condition

**Severity:** 🟡 MEDIUM

**File:** `web/js/render.js`

**Functions:** `propagateBatchViaWorker()` and `propWorker.onmessage`

## Root Cause

A single module-level variable `pendingWorkerResolve` stores the resolve callback. At 12 Hz with a 1500-object catalog, two `propagateBatchViaWorker()` calls can be in-flight simultaneously. The second call overwrites `pendingWorkerResolve`, leaving the first promise permanently unresolved (leak) and the second resolved with potentially stale data.

## Broken Code

```jsx
// web/js/render.js
let pendingWorkerResolve = null;  // ← BUG: single slot

async function propagateBatchViaWorker(noradList, date) {
    return new Promise((resolve) => {
        pendingWorkerResolve = resolve;   // ← BUG: overwrites any in-flight request
        propWorker.postMessage({...});
        setTimeout(() => {
            if (pendingWorkerResolve) {
                pendingWorkerResolve({...});  pendingWorkerResolve = null;
            }
        }, 3000);
    });
}

propWorker.onmessage = function(e) {
    if (e.data.type === 'positions' && pendingWorkerResolve) {
        pendingWorkerResolve(e.data);     // ← BUG: could resolve wrong promise
        pendingWorkerResolve = null;
    }
};
```

## Fixed Code

```jsx
// web/js/render.js — FIXED
let workerRequestId = 0;
const pendingWorkerResolves = new Map();

async function propagateBatchViaWorker(noradList, date) {
    if (!propWorker) initWorker();
    const reqId = ++workerRequestId;
    return new Promise((resolve) => {
        pendingWorkerResolves.set(reqId, resolve);
        propWorker.postMessage({ type: 'propagate', reqId, norads: noradList, dateISO: date.toISOString() });
        setTimeout(() => {
            if (pendingWorkerResolves.has(reqId)) {
                pendingWorkerResolves.get(reqId)({ type: 'positions', results: [], dateISO: date.toISOString() });
                pendingWorkerResolves.delete(reqId);
            }
        }, 3000);
    });
}

// In propWorker.onmessage:
propWorker.onmessage = function(e) {
    if (e.data.type === 'positions') {
        const resolve = pendingWorkerResolves.get(e.data.reqId);
        if (resolve) { resolve(e.data); pendingWorkerResolves.delete(e.data.reqId); }
    }
    // also handle 'catalogLoaded' type...
};

// In worker blob: echo reqId back
self.postMessage({ type: 'positions', reqId: msg.reqId, results, dateISO: msg.dateISO });
```

## AI Prompt

> In `web/js/render.js`, `propagateBatchViaWorker` stores the promise resolve callback in a single `pendingWorkerResolve` variable, creating a race condition at 12 Hz. Replace it with a `Map<number, resolve>` called `pendingWorkerResolves` keyed by an incrementing `workerRequestId`. Pass `reqId` in `postMessage` to the worker, echo it back in the worker's `postMessage`, and in `propWorker.onmessage` resolve and delete by `reqId`. Update the 3s timeout similarly.
> 

---

# ✨ 🟡 BUG-09 (NEW) — `sdr/passes.py:_load_tle_from_cache` substring NORAD match causes false positives

**Severity:** 🟡 MEDIUM

**File:** `sdr/passes.py`

**Function:** `_load_tle_from_cache()`

## Root Cause

The TLE cache search uses `str(norad) in ln` which performs a substring match on the entire TLE line. NORAD 25544 (ISS) would match a line containing 125544 or 325544 because `"25544"` is a substring of those strings. TLE line 1 format has the NORAD ID at columns 3–7 (0-indexed), so the check must be positional.

## Broken Code

```python
# sdr/passes.py
for i, ln in enumerate(lines):
    if ln.startswith("1 ") and str(norad) in ln:   # ← BUG: substring match, false positives
        if i + 1 < len(lines) and lines[i + 1].startswith("2 "):
            return ln, lines[i + 1]
```

## Fixed Code

```python
# sdr/passes.py — FIXED
for i, ln in enumerate(lines):
    if ln.startswith("1 ") and len(ln) >= 7:
        # NORAD ID occupies cols 2-6 (1-indexed: 3-7); strip and compare
        tle_norad = ln[2:7].strip()
        if tle_norad == str(norad):                  # ← FIXED: exact positional match
            if i + 1 < len(lines) and lines[i + 1].startswith("2 "):
                return ln, lines[i + 1]
```

## AI Prompt

> In `sdr/passes.py`, `_load_tle_from_cache` uses `str(norad) in ln` for a substring match which can match wrong objects (e.g. searching for NORAD 25544 could match a line for 125544). Fix it to do an exact positional check: TLE line 1 has the NORAD ID at column indices 2–6 (0-based). Replace the substring check with `ln[2:7].strip() == str(norad)` after the `ln.startswith("1 ")` check.
> 

---

# ✨ 🟡 BUG-10 (NEW) — `agent/maneuver.py:generate_recommendation` inline rationale fallback is dead code

**Severity:** 🟡 MEDIUM

**File:** `agent/maneuver.py`

**Function:** `generate_recommendation()`

## Root Cause

The condition to trigger the inline fallback rationale is:

```python
if not rationale or "Rule-based" in rationale and len(rationale) < 20:
```

Python operator precedence: `and` binds tighter than `or`, so this parses as:

```python
if (not rationale) or ("Rule-based" in rationale and len(rationale) < 20):
```

The `get_rationale()` fallback string starts with `"Rule-based fallback: high-risk event per CARA thresholds..."` which is **~230 characters long** — far more than 20. The condition `len(rationale) < 20` will **never be True** for any non-empty rationale. The inline fallback block is permanently dead code. Events with non-`evt-0001` IDs will always receive the long generic fallback from `trace.py`, which may have stale mission-specific details.

## Broken Code

```python
# agent/maneuver.py
rationale = get_rationale(event.get("event_id", ""))
if not rationale or "Rule-based" in rationale and len(rationale) < 20:  # ← BUG: len<20 never True
    rationale = (   # ← This code is NEVER reached
        f"High-risk event (Pc={event.get('probability_of_collision'):.2e}). ..."
    )
```

## Fixed Code

```python
# agent/maneuver.py — FIXED
rationale = get_rationale(event.get("event_id", ""))
# Use inline fallback if rationale is empty OR is the generic rule-based fallback (not mission-specific)
if not rationale or rationale.startswith("Rule-based fallback:"):   # ← FIXED: correct sentinel
    rationale = (
        f"High-risk event (Pc={event.get('probability_of_collision', 0.0):.2e}). "
        f"Selected {oid} for {dv} m/s {direction} burn T-{lead}h. "
        f"Drift model gives +{sim.get('delta_miss_km', 0)} km miss. "
        f"Rescreened Pc={pred_pc:.2e} (below {PC_HIGH_RISK})."
    )
```

## AI Prompt

> In `agent/maneuver.py:generate_recommendation`, the inline fallback rationale condition is `if not rationale or "Rule-based" in rationale and len(rationale) < 20`. Due to Python operator precedence, `and` binds tighter than `or`, and the `len(rationale) < 20` check never triggers because the fallback string from `trace.py` is ~230 chars. Change the condition to `if not rationale or rationale.startswith("Rule-based fallback:")` so the inline (event-specific) rationale is actually used for non-golden events.
> 

---

# ✨ 🟡 BUG-11 (NEW) — `ml/score.py:compute_metrics` hardcoded NORAD literals `{24946, 22675}`

**Severity:** 🟡 MEDIUM

**File:** `ml/score.py`

**Function:** `compute_metrics()`

## Root Cause

`compute_metrics` hardcodes `{24946, 22675}` in the Iridium-Cosmos rank check instead of importing from `config`. The function already imports `PC_HIGH_RISK` and `RISK_XGB_MODEL` from config.

## Broken Code

```python
# ml/score.py — inside compute_metrics()
for e in events:
    if {int(e.get("primary", -1)), int(e.get("secondary", -1))} == {24946, 22675}:   # ← BUG
        ir_rank = int(e.get("rank", 999))
        break
```

## Fixed Code

```python
# ml/score.py — FIXED
from config import PC_HIGH_RISK, RISK_XGB_MODEL, IRIDIUM_33_NORAD, COSMOS_2251_NORAD

for e in events:
    if {int(e.get("primary", -1)), int(e.get("secondary", -1))} == {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}:
        ir_rank = int(e.get("rank", 999))
        break
```

## AI Prompt

> In `ml/score.py`, update `from config import PC_HIGH_RISK, RISK_XGB_MODEL` to also import `IRIDIUM_33_NORAD, COSMOS_2251_NORAD`. Then in `compute_metrics()`, replace `{24946, 22675}` with `{IRIDIUM_33_NORAD, COSMOS_2251_NORAD}`.
> 

---

# ✨ 🟡 BUG-12 (NEW) — `ml/__main__.py` hardcoded NORAD literals `{24946, 22675}` in success check

**Severity:** 🟡 MEDIUM

**File:** `ml/__main__.py`

**Function:** `main()`

## Root Cause

Same config bypass pattern as BUG-11. The module already imports `RISK_XGB_MODEL` from config but forgets the NORAD constants.

## Broken Code

```python
# ml/__main__.py
ir_pair = {24946, 22675}   # ← BUG: raw literals
if {int(top.get("primary", -1)), int(top.get("secondary", -1))} == ir_pair and top.get("rank") == 1:
    print("SUCCESS: Iridium-Cosmos (24946 × 22675) ranks #1 ...")   # ← BUG: literal in string
else:
    print(f"WARNING: ... Iridium-Cosmos must be #1 ...")  # partial literal
```

## Fixed Code

```python
# ml/__main__.py — FIXED
from config import RISK_XGB_MODEL, IRIDIUM_33_NORAD, COSMOS_2251_NORAD

ir_pair = {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}
if {int(top.get("primary", -1)), int(top.get("secondary", -1))} == ir_pair and top.get("rank") == 1:
    print(f"SUCCESS: Iridium-Cosmos ({IRIDIUM_33_NORAD} × {COSMOS_2251_NORAD}) ranks #1 (required by Phase 5 DoD).")
```

## AI Prompt

> In `ml/__main__.py`, update `from config import RISK_XGB_MODEL` to also import `IRIDIUM_33_NORAD, COSMOS_2251_NORAD`. Then replace `ir_pair = {24946, 22675}` with `ir_pair = {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}` and update the print strings to use f-string interpolation.
> 

---

# ✨ 🟡 BUG-13 (NEW) — `scripts/verify_timeline.py` hardcodes NORAD literals as module constants

**Severity:** 🟡 MEDIUM (breaks the single-source-of-truth contract)

**File:** `scripts/verify_timeline.py`

**Lines:** 14–15

## Root Cause

The CI gate script defines its own `IRIDIUM_33 = 24946` and `COSMOS_2251 = 22675` instead of importing from `config.py`. This is the **most visible contract violation** because this script is the final CI gate — if the pair IDs ever change in config, the CI gate would silently check the wrong pair.

## Broken Code

```python
# scripts/verify_timeline.py
IRIDIUM_33 = 24946   # ← BUG: should import from config
COSMOS_2251 = 22675  # ← BUG
```

## Fixed Code

```python
# scripts/verify_timeline.py — FIXED
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # repo root
from config import IRIDIUM_33_NORAD as IRIDIUM_33, COSMOS_2251_NORAD as COSMOS_2251
# (remove the literal assignment lines)
```

## AI Prompt

> In `scripts/verify_timeline.py`, remove the literal assignments `IRIDIUM_33 = 24946` and `COSMOS_2251 = 22675`. Add a sys.path insert to reach the repo root, then import: `from config import IRIDIUM_33_NORAD as IRIDIUM_33, COSMOS_2251_NORAD as COSMOS_2251`. The rest of the script uses these names so no further changes are needed.
> 

---

# 🟡 BUG-14 — `astrashield/pipeline.py` hardcoded NORAD literals in `_ensure_golden_iridium_cosmos_event` and `verify`

**Severity:** 🟡 MEDIUM

**File:** `astrashield/pipeline.py`

## Root Cause

`_ensure_golden_iridium_cosmos_event()` and `verify()` both use raw `{24946, 22675}` sets. The file imports `PC_HIGH_RISK` and `SCREEN_DISTANCE_KM` from config but not the NORAD constants.

## Broken Code

```python
# astrashield/pipeline.py — multiple occurrences
ir_pair = {24946, 22675}                    # ← line ~269 BUG
"primary": 24946,                           # ← line ~277 BUG
"secondary": 22675,                         # ← line ~278 BUG
if pair != {24946, 22675} or top.get("rank") != 1:   # ← line ~359 BUG
f"(expected 24946/22675 rank 1)"            # ← line ~362 BUG
```

## Fixed Code

```python
from config import PC_HIGH_RISK, SCREEN_DISTANCE_KM, IRIDIUM_33_NORAD, COSMOS_2251_NORAD

ir_pair = {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}
"primary": IRIDIUM_33_NORAD,
"secondary": COSMOS_2251_NORAD,
if pair != {IRIDIUM_33_NORAD, COSMOS_2251_NORAD} or top.get("rank") != 1:
f"(expected {IRIDIUM_33_NORAD}/{COSMOS_2251_NORAD} rank 1)"
```

## AI Prompt

> In `astrashield/pipeline.py`, update `from config import PC_HIGH_RISK, SCREEN_DISTANCE_KM` to also import `IRIDIUM_33_NORAD, COSMOS_2251_NORAD`. Then global find-replace `24946` → `IRIDIUM_33_NORAD` and `22675` → `COSMOS_2251_NORAD` throughout the file.
> 

---

# 🟡 BUG-15 — `conjunction/validate.py` module-level NORAD literals bypass config

**Severity:** 🟡 MEDIUM

**File:** `conjunction/validate.py`

**Lines:** 9–10

## Broken Code

```python
from config import SCREEN_DISTANCE_KM
IRIDIUM = 24946   # ← BUG
COSMOS = 22675    # ← BUG
```

## Fixed Code

```python
from config import SCREEN_DISTANCE_KM, IRIDIUM_33_NORAD as IRIDIUM, COSMOS_2251_NORAD as COSMOS
# (delete the literal lines)
```

## AI Prompt

> In `conjunction/validate.py`, remove the module-level literal assignments `IRIDIUM = 24946` and `COSMOS = 22675`. Update the existing `from config import SCREEN_DISTANCE_KM` to: `from config import SCREEN_DISTANCE_KM, IRIDIUM_33_NORAD as IRIDIUM, COSMOS_2251_NORAD as COSMOS`.
> 

---

# 🟡 BUG-16 — `agent/maneuver.py:choose_maneuver_object_id` fallback returns raw `24946`

**Severity:** 🟡 MEDIUM

**File:** `agent/maneuver.py`

**Function:** `choose_maneuver_object_id()`

## Broken Code

```python
if prim is not None:
    return int(prim)
if sec is not None:
    return int(sec)
return 24946   # ← BUG: should use config constant
```

## Fixed Code

```python
try:
    from config import PC_HIGH_RISK, IRIDIUM_33_NORAD
except ImportError:
    ...
    from config import PC_HIGH_RISK, IRIDIUM_33_NORAD

    return IRIDIUM_33_NORAD   # ← FIXED
```

## AI Prompt

> In `agent/maneuver.py`, update both `from config import PC_HIGH_RISK` lines (the try and except branches) to also import `IRIDIUM_33_NORAD`. Then change the final `return 24946` in `choose_maneuver_object_id()` to `return IRIDIUM_33_NORAD`.
> 

---

# 🟡 BUG-17 — `ingest/__main__.py:load_timeline` skeleton uses hardcoded `1e-4` and `5.0`

**Severity:** 🟡 MEDIUM

**File:** `ingest/__main__.py`

**Function:** `load_timeline()`

## Root Cause

The fallback skeleton (when no timeline.json exists) hardcodes `"PC_HIGH_RISK": 1e-4` and `"SCREEN_DISTANCE_KM": 5.0` instead of the config values. The file imports `ALTITUDE_FILTER_KM` and `MAX_OBJECTS` from config but forgets the risk constants.

## Broken Code

```python
# ingest/__main__.py
from config import ALTITUDE_FILTER_KM, MAX_OBJECTS

def load_timeline():
    ...
    return {
        "meta": {
            ...
            "config": {"PC_HIGH_RISK": 1e-4, "SCREEN_DISTANCE_KM": 5.0},  # ← BUG
        },
        ...
    }
```

## Fixed Code

```python
from config import ALTITUDE_FILTER_KM, MAX_OBJECTS, PC_HIGH_RISK, SCREEN_DISTANCE_KM

def load_timeline():
    ...
    return {
        "meta": {
            ...
            "config": {"PC_HIGH_RISK": PC_HIGH_RISK, "SCREEN_DISTANCE_KM": SCREEN_DISTANCE_KM},  # ← FIXED
        },
        ...
    }
```

## AI Prompt

> In `ingest/__main__.py`, update `from config import ALTITUDE_FILTER_KM, MAX_OBJECTS` to also import `PC_HIGH_RISK, SCREEN_DISTANCE_KM`. Then in `load_timeline()`, replace `"PC_HIGH_RISK": 1e-4, "SCREEN_DISTANCE_KM": 5.0` with `"PC_HIGH_RISK": PC_HIGH_RISK, "SCREEN_DISTANCE_KM": SCREEN_DISTANCE_KM`.
> 

---

# 🟡 BUG-18 — `sdr/decode.py` creates directory at import time (side effect)

**Severity:** 🟡 MEDIUM

**File:** `sdr/decode.py`

**Line:** Module-level (runs on every `import sdr`)

## Broken Code

```python
SDR_SAMPLES_DIR = Path("data/sdr_samples")
SDR_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)  # ← BUG: side effect at import time
```

## Fixed Code

```python
SDR_SAMPLES_DIR = Path("data/sdr_samples")

def _ensure_sdr_dir() -> None:
    SDR_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

# Call _ensure_sdr_dir() inside decode_pipeline() and _ensure_placeholder()
```

## AI Prompt

> In `sdr/decode.py`, move `SDR_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)` out of module scope and into a private helper function `_ensure_sdr_dir()`. Call it at the start of any function that actually writes to the directory (e.g. `decode_pipeline` and `_ensure_placeholder`). This prevents unintended directory creation on import.
> 

---

# 🟢 BUG-19 — `ingest/celestrak.py:_perigee_apogee_alt_km` redundant exception types in `except` clause

**Severity:** 🟢 LOW

**File:** `ingest/celestrak.py`

**Function:** `_perigee_apogee_alt_km()`

## Broken Code

```python
except (ValueError, TypeError, ZeroDivisionError, AttributeError, Exception) as exc:
    # ← BUG: Exception is the base class of all others — specific types are redundant
    return -9999.0, -9999.0
```

## Fixed Code

```python
except Exception:  # noqa: BLE001
    return -9999.0, -9999.0
```

## AI Prompt

> In `ingest/celestrak.py`, simplify the `except` clause in `_perigee_apogee_alt_km` from `except (ValueError, TypeError, ZeroDivisionError, AttributeError, Exception)` to just `except Exception`. The specific types are all subclasses of `Exception` and are redundant.
> 

---

# 🟢 BUG-20 — `graphify-out/` directory still git-tracked despite `.gitignore`

**Severity:** 🟢 LOW

**Location:** Repo root `graphify-out/`

## Fixed Code

```bash
git rm -r --cached graphify-out/
git commit -m "chore: untrack graphify-out/ (already in .gitignore)"
```

## AI Prompt

> `graphify-out/` is tracked by git even though `.gitignore` lists it. Run `git rm -r --cached graphify-out/` then commit. This does not delete the directory from disk.
> 

---

# 🟢 BUG-21 — [README.md](http://README.md) is v0 placeholder (major judge impact)

**Severity:** 🟠 HIGH for judges / 🟢 LOW for runtime

**File:** `README.md`

## AI Prompt

> Rewrite `README.md` from scratch. The current content says "Fresh repo with initial architecture contract". Replace with: (1) one-line project description, (2) Quick Start with `pip install -r requirements.txt`, `python -m astrashield build --fixture data/golden/fixtures`, `python -m server`, open URL, (3) Architecture section listing all 9 phases, (4) CI section with the 3 commands from `.github/workflows/ci.yml`, (5) Requirements noting Python 3.11+. Target under 80 lines.
> 

---

# 🟢 BUG-22 — `server/timeline.py` reads from disk on every single API request (no caching)

**Severity:** 🟢 LOW (performance)

**File:** `server/timeline.py`

## Root Cause

`get_meta()`, `get_catalog()`, `get_events()`, `get_recommendations()`, `get_sdr_passes()` and `get_timeline_summary()` each call `load_timeline()` which opens and parses `timeline.json` from disk on **every call**. During the [Socket.IO](http://Socket.IO) replay loop every 25 seconds, 5–6 disk reads happen per cycle. Under the REST+Socket load of a live demo this adds unnecessary latency.

## Fixed Code

```python
# server/timeline.py — FIXED: add simple module-level cache
import time

_cache: dict | None = None
_cache_time: float = 0.0
CACHE_TTL = 10.0  # seconds

def load_timeline() -> dict:
    global _cache, _cache_time
    now = time.monotonic()
    if _cache is not None and (now - _cache_time) < CACHE_TTL:
        return _cache
    if not TIMELINE_PATH.exists():
        return {"meta": {}, "catalog": [], "events": [], "recommendations": [], "sdr_passes": []}
    with TIMELINE_PATH.open("r", encoding="utf-8") as f:
        _cache = json.load(f)
    _cache_time = now
    return _cache
```

## AI Prompt

> In `server/timeline.py`, add a simple TTL cache to `load_timeline()`. Introduce module-level variables `_cache: dict | None = None`, `_cache_time: float = 0.0`, and `CACHE_TTL = 10.0`. At the start of `load_timeline()`, if `_cache is not None` and `time.monotonic() - _cache_time < CACHE_TTL`, return `_cache`. Otherwise load from disk, update `_cache` and `_cache_time`, then return. This reduces disk reads from 5–6 per replay cycle to at most 1 per 10 seconds.
> 

---

# ✨ 🟠 BUG-23 (NEW) — `render.js` hero entities never move — `if (entity.position)` guard always fails

**Severity:** 🟠 HIGH (hero satellites frozen at globe center)

**File:** `web/js/render.js`

**Function:** `updatePositions()` — hero entity update loop

## Root Cause

When a hero entity is created with `viewer.entities.add({name, point, label, path})`, **no `position` property is included**. In CesiumJS, `entity.position` is therefore `undefined`. Later in the update loop:

```jsx
if (entity.position) entity.position = cart;  // for the point
```

`entity.position` evaluates to `undefined` → falsy → the assignment **never executes**. The hero satellite's point and label stay at their initial unset position (Cesium defaults to globe center or NaN). Heroes appear frozen at 0°N, 0°E (equator/prime meridian) regardless of propagation.

## Broken Code

```jsx
// web/js/render.js — createHeroEntity()
const entity = viewer.entities.add({
    name: name || ('SAT ' + norad),
    point: { pixelSize: 7, color: color, ... },
    label: { text: name || String(norad), ... },
    path: { show: false }
    // ← BUG: no 'position' property defined
});

// web/js/render.js — updatePositions() hero loop
heroEntities.forEach((entity, norad) => {
    ...
    const cart = Cesium.Cartesian3.fromDegrees(lon, lat, h * 1000);
    if (entity.position) entity.position = cart;  // ← BUG: entity.position is undefined, guard always false
```

## Fixed Code

```jsx
// web/js/render.js — createHeroEntity() — FIXED: add position to entity
const entity = viewer.entities.add({
    name: name || ('SAT ' + norad),
    position: Cesium.Cartesian3.ZERO,  // ← FIXED: initialize so property exists
    point: { pixelSize: 7, color: color, ... },
    label: { text: name || String(norad), ... },
    path: { show: false }
});

// web/js/render.js — updatePositions() — FIXED: remove the falsy guard
heroEntities.forEach((entity, norad) => {
    ...
    const cart = Cesium.Cartesian3.fromDegrees(lon, lat, h * 1000);
    entity.position = cart;  // ← FIXED: assign unconditionally
```

## AI Prompt

> In `web/js/render.js`, the `createHeroEntity` function creates a Cesium entity with `point`, `label`, and `path` properties but **no `position` property**. Later in `updatePositions()`, the guard `if (entity.position) entity.position = cart` evaluates to false because `entity.position` is `undefined`, so heroes never move. Fix in two places: (1) in `createHeroEntity`, add `position: Cesium.Cartesian3.ZERO` to the entity definition; (2) in `updatePositions()`, remove the `if (entity.position)` guard and just write `entity.position = cart` directly.
> 

---

# ✨ 🟠 BUG-27 (NEW) — `agent/trace.py` NORAD IDs swapped in golden rationale — UI tells judges Iridium-33 = 22675 (wrong)

**Severity:** 🟠 HIGH (factually wrong data shown on UI to judges)

**File:** `agent/trace.py`

**Lines:** `_norads = sorted(DEMO_FORCED_NORADS)` and `_irid = _norads[0]`

## Root Cause

```python
_norads = sorted(DEMO_FORCED_NORADS)  # DEMO_FORCED_NORADS = {24946, 22675}
_irid = _norads[0]                    # sorted ascending: [22675, 24946][0] = 22675 ← BUG: this is COSMOS!
_cos = _norads[1]                     # [22675, 24946][1] = 24946 ← BUG: this is IRIDIUM!
```

`sorted({24946, 22675})` returns `[22675, 24946]` (ascending numeric order). So:

- `_irid = 22675` — but 22675 is **COSMOS-2251**, not Iridium-33
- `_cos = 24946` — but 24946 is **IRIDIUM-33**, not Cosmos-2251

The cached rationale then reads:

> *"High-risk conjunction ... between IRIDIUM-33 (22675) and COSMOS-2251 (24946)"*
> 

Every judge who opens the "Why this risk?" SHAP panel and reads the event rationale will see the NORAD IDs assigned to the **wrong satellite**. Iridium-33 is NORAD 24946; Cosmos-2251 is NORAD 22675.

## Broken Code

```python
# agent/trace.py
from config import CPA_SIGMA_KM, DEMO_FORCED_NORADS, DRIFT_KM_PER_MPS_PER_DAY, PC_HIGH_RISK

_norads = sorted(DEMO_FORCED_NORADS)   # ascending: [22675, 24946]
_irid = _norads[0]  # ← BUG: assigns 22675 (COSMOS-2251) to _irid
_cos  = _norads[1]  # ← BUG: assigns 24946 (IRIDIUM-33) to _cos

CACHED_RATIONALES: dict[str, str] = {
    "evt-0001": (
        f"High-risk conjunction ... between IRIDIUM-33 ({_irid}) "
        f"and COSMOS-2251 ({_cos}) ..."
        # ← BUG: prints "IRIDIUM-33 (22675)" and "COSMOS-2251 (24946)" — BOTH WRONG
    )
}
```

## Fixed Code

```python
# agent/trace.py — FIXED
from config import (
    CPA_SIGMA_KM, DEMO_FORCED_NORADS, DRIFT_KM_PER_MPS_PER_DAY, PC_HIGH_RISK,
    IRIDIUM_33_NORAD, COSMOS_2251_NORAD,   # ← import the specific constants
)

# Remove the _norads = sorted(...) / _irid / _cos lines entirely.
# Use the named constants directly:
CACHED_RATIONALES: dict[str, str] = {
    "evt-0001": (
        f"High-risk conjunction ... between IRIDIUM-33 ({IRIDIUM_33_NORAD}) "
        f"and COSMOS-2251 ({COSMOS_2251_NORAD}) ..."  # ← FIXED: correct assignment
    )
}
```

## AI Prompt

> In `agent/trace.py`, the variables `_irid` and `_cos` are assigned via `sorted(DEMO_FORCED_NORADS)`. Since `sorted({24946, 22675})` returns `[22675, 24946]` (ascending), `_irid` gets `22675` (which is COSMOS-2251) and `_cos` gets `24946` (which is IRIDIUM-33). The cached rationale for `evt-0001` therefore says "IRIDIUM-33 (22675)" which is factually wrong. Fix: add `IRIDIUM_33_NORAD, COSMOS_2251_NORAD` to the config import, delete the `_norads`/`_irid`/`_cos` lines, and replace `{_irid}` with `{IRIDIUM_33_NORAD}` and `{_cos}` with `{COSMOS_2251_NORAD}` in the rationale string.
> 

---

# ✨ 🔴 BUG-24 (NEW) — Web Worker blob uses relative `importScripts` path — satellite.js NEVER loads, globe shows ZERO satellites

**Severity:** 🔴 CRITICAL (entire globe empty at runtime)

**File:** `web/js/render.js`

**Function:** `initWorker()` — inline blob worker creation

## Root Cause

The propagation Web Worker is created from an inline `Blob` string via `URL.createObjectURL`. When a worker is created this way, its **base URL is the blob URL itself** (e.g., `blob:http://127.0.0.1:5000/uuid-...`), **not the page URL**.

The worker blob starts with:

```jsx
importScripts('assets/satellite.min.js');
```

This relative path resolves relative to `blob:http://127.0.0.1:5000/...` — not the page origin. The browser tries to fetch `blob:http://127.0.0.1:5000/assets/satellite.min.js` which **does not exist**. `importScripts` throws a `NetworkError`. The catch is silent:

```jsx
try {
    const rec = satellite.twoline2satrec(item.tle1, item.tle2);
    // ← satellite is undefined → ReferenceError → silently caught
}
catch (err) {}
```

Every propagation returns `results: []`. The main thread receives empty batches. All 1500+ catalog point primitives stay at `Cesium.Cartesian3.ZERO` (position 0,0,0 = Earth center = inside Earth). **The globe shows no satellites at all.**

## Broken Code

```jsx
// web/js/render.js — initWorker()
const workerSrc = `
    importScripts('assets/satellite.min.js');  // ← BUG: relative to blob URL, not page origin
    ...
`;
const blob = new Blob([workerSrc], { type: 'application/javascript' });
const url = URL.createObjectURL(blob);
propWorker = new Worker(url);
```

## Fixed Code

```jsx
// web/js/render.js — initWorker() — FIXED
// Compute absolute URL BEFORE putting it in the blob string
const satelliteJsAbsoluteUrl = new URL('/assets/satellite.min.js', location.origin).href;

const workerSrc = `
    importScripts('${satelliteJsAbsoluteUrl}');  // ← FIXED: absolute URL resolves correctly from blob worker
    ...
`;
const blob = new Blob([workerSrc], { type: 'application/javascript' });
const url = URL.createObjectURL(blob);
propWorker = new Worker(url);
```

## AI Prompt

> In `web/js/render.js:initWorker()`, the inline blob Web Worker starts with `importScripts('assets/satellite.min.js')`. When a worker is created from `URL.createObjectURL(blob)`, its base URL is the blob URL, not the page URL. The relative path `assets/satellite.min.js` cannot be resolved, so `satellite` is undefined in the worker, all propagation calls fail silently with `try/catch`, and `results: []` is returned every frame — making the entire globe empty. Fix: before building the blob string, compute `const satelliteJsAbsoluteUrl = new URL('/assets/satellite.min.js', location.origin).href;` and interpolate that into the `importScripts()` call in the template literal.
> 

---

# ✨ 🟡 BUG-25 (NEW) — `server/api.py` simulate_maneuver worker thread catches only 4 exception types — silently loses errors

**Severity:** 🟡 MEDIUM

**File:** `server/api.py`

**Function:** `api_simulate_maneuver()` → inner `_worker()`

## Root Cause

The `_worker` thread (daemon) that calls `simulate_maneuver()` and pushes results via [Socket.IO](http://Socket.IO) only catches:

```python
except (ValueError, TypeError, KeyError, AttributeError) as exc:
```

This misses common exceptions like `RuntimeError`, `IndexError`, `ZeroDivisionError`, `OverflowError`, `ArithmeticError`, `NameError`, and any custom exceptions from `agent/tools.py`. If any of these are raised, the daemon thread terminates silently. The client:

- Never receives the `recommendation` result socket event
- Never receives the error `recommendation` event
- The "Simulate Avoidance Burn" button re-enables but shows no result
- The maneuver panel stays frozen

## Broken Code

```python
# server/api.py — _worker() in api_simulate_maneuver
def _worker() -> None:
    try:
        sim = simulate_maneuver(event, int(oid), dv, direction, lead)
        ...
        sio.emit("recommendation", rec_like)
    except (ValueError, TypeError, KeyError, AttributeError) as exc:   # ← BUG: too narrow
        sio = get_socketio()
        if sio is not None:
            sio.emit("recommendation", {
                "event_id": event_id,
                "action": "SIMULATE_ERROR",
                "error": str(exc),
            })
```

## Fixed Code

```python
# server/api.py — FIXED
def _worker() -> None:
    try:
        sim = simulate_maneuver(event, int(oid), dv, direction, lead)
        ...
        sio.emit("recommendation", rec_like)
    except Exception as exc:   # ← FIXED: catches all errors including RuntimeError, IndexError, etc.
        print(f"[api] simulate_maneuver worker failed: {type(exc).__name__}: {exc}")
        sio = get_socketio()
        if sio is not None:
            sio.emit("recommendation", {
                "event_id": event_id,
                "action": "SIMULATE_ERROR",
                "error": f"{type(exc).__name__}: {exc}",
            })
```

## AI Prompt

> In `server/api.py`, the inner `_worker` function inside `api_simulate_maneuver` catches only `(ValueError, TypeError, KeyError, AttributeError)`. Any other exception (e.g., `RuntimeError`, `IndexError`, `OverflowError` from agent/tools) will silently terminate the daemon thread without emitting the error event to the client. Change `except (ValueError, TypeError, KeyError, AttributeError) as exc:` to `except Exception as exc:` and add a `print(f"[api] simulate_maneuver worker failed: {type(exc).__name__}: {exc}")` before the socket emit.
> 

---

# ✨ 🟡 BUG-26 (NEW) — `sdr/__init__.py` unconditionally imports `decode.py` at package level — forces `mkdir()` on every server startup

**Severity:** 🟡 MEDIUM (worsens impact of BUG-18)

**File:** `sdr/__init__.py`

**Impact chain:** `server/timeline.py:get_sdr_passes()` → `from sdr.passes import get_predicted_passes` → runs `sdr/__init__.py` → `from .decode import decode_pipeline` → `decode.py` module-level → `SDR_SAMPLES_DIR.mkdir()`

## Root Cause

`sdr/__init__.py` has at the top:

```python
from .passes import get_predicted_passes, TARGETS
from .decode import decode_pipeline, list_decoders       # ← triggers decode.py module level
from .serial_link import SerialRotorLink, send_rotor_command
```

This means ANY `import sdr` (or `from sdr.passes import ...`) runs `decode.py` module level, which calls `SDR_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)`. This is triggered:

- At server startup when `server/timeline.py` calls `from sdr.passes import get_predicted_passes`
- At import time in any test that imports `sdr`
- In CI on every pytest invocation

The directory is created at the **current working directory** of the process, which may not be the repo root in CI, creating `data/sdr_samples/` in the wrong location.

## Fixed Code

```python
# sdr/__init__.py — FIXED: lazy imports to avoid module-level side effects
# Move the unconditional imports to lazy getters or at minimum after BUG-18 is fixed.
# If decode.py is fixed to not mkdir at module level (BUG-18), this file is safe as-is.
# The quickest fix is to apply BUG-18 fix first, then this issue resolves automatically.

# However, also consider removing decode/serial from __init__ for better encapsulation:
from .passes import get_predicted_passes, TARGETS
# Keep decode/serial_link as explicit imports only where needed:
# from .decode import decode_pipeline, list_decoders  # ← REMOVE from __init__
# from .serial_link import SerialRotorLink, send_rotor_command  # ← REMOVE from __init__

__all__ = ["get_predicted_passes", "TARGETS"]  # expose only the primary interface
```

## AI Prompt

> `sdr/__init__.py` unconditionally imports `from .decode import decode_pipeline, list_decoders`. Since `decode.py` has a module-level `SDR_SAMPLES_DIR.mkdir()` call (BUG-18), this side effect fires whenever anything does `import sdr` or `from sdr.passes import ...` — including `server/timeline.py` on every server start. Fix in order: (1) apply BUG-18 fix to `decode.py` first (move mkdir inside a function), (2) then optionally remove the `decode` and `serial_link` imports from `sdr/__init__.py` if they are not needed at package level.
> 

---

# ✨ 🟡 BUG-28 (NEW) — `astrashield/pipeline.py:_write_skeleton_with_catalog()` hardcodes sim window dates instead of config constants

**Severity:** 🟡 MEDIUM

**File:** `astrashield/pipeline.py`

**Function:** `_write_skeleton_with_catalog()`

## Root Cause

The function that writes the initial `timeline.json` skeleton for `--fixture` CI runs hardcodes the simulation window directly as string literals:

```python
"sim_start_utc": "2026-06-12T00:00:00Z",
"sim_end_utc": "2026-06-19T00:00:00Z",
"step_seconds": 60,
"propagation_days": 7,
```

But `config.py` already exports `SIM_START_UTC`, `SIM_END_UTC`, `PROPAGATION_STEP_SECONDS`, and `PROPAGATION_DAYS` — and all other phases import these constants. If the sim window ever changes in `config.py`, the fixture skeleton will still embed the old dates, causing **mismatch between the skeleton meta and the propagation output**. Tests that read `meta.sim_start_utc` will see the wrong start date while the `.npy` cache is computed from the config value.

The same function already uses `PC_HIGH_RISK` and `SCREEN_DISTANCE_KM` from config, making the omission inconsistent.

## Broken Code

```python
# astrashield/pipeline.py
from config import PC_HIGH_RISK, SCREEN_DISTANCE_KM   # ← only these two imported

def _write_skeleton_with_catalog(catalog: list[dict[str, Any]]) -> dict[str, Any]:
    tl: dict[str, Any] = {
        "meta": {
            "generated_utc": now,
            "sim_start_utc": "2026-06-12T00:00:00Z",   # ← BUG: hardcoded literal
            "sim_end_utc": "2026-06-19T00:00:00Z",     # ← BUG: hardcoded literal
            "step_seconds": 60,                         # ← BUG: hardcoded literal
            "propagation_days": 7,                      # ← BUG: hardcoded literal
            "config": {"PC_HIGH_RISK": PC_HIGH_RISK, "SCREEN_DISTANCE_KM": SCREEN_DISTANCE_KM},
        },
        ...
    }
```

## Fixed Code

```python
# astrashield/pipeline.py — FIXED
from config import (
    PC_HIGH_RISK, SCREEN_DISTANCE_KM,
    SIM_START_UTC, SIM_END_UTC,           # ← ADD
    PROPAGATION_STEP_SECONDS,             # ← ADD
    PROPAGATION_DAYS,                     # ← ADD
)

def _write_skeleton_with_catalog(catalog: list[dict[str, Any]]) -> dict[str, Any]:
    tl: dict[str, Any] = {
        "meta": {
            "generated_utc": now,
            "sim_start_utc": SIM_START_UTC,            # ← FIXED: from config
            "sim_end_utc": SIM_END_UTC,                # ← FIXED: from config
            "step_seconds": PROPAGATION_STEP_SECONDS,  # ← FIXED: from config
            "propagation_days": PROPAGATION_DAYS,      # ← FIXED: from config
            "config": {"PC_HIGH_RISK": PC_HIGH_RISK, "SCREEN_DISTANCE_KM": SCREEN_DISTANCE_KM},
        },
        ...
    }
```

## AI Prompt

> In `astrashield/pipeline.py`, `_write_skeleton_with_catalog()` hardcodes `"sim_start_utc": "2026-06-12T00:00:00Z"`, `"sim_end_utc": "2026-06-19T00:00:00Z"`, `"step_seconds": 60`, and `"propagation_days": 7`. These should come from config (as do `PC_HIGH_RISK` and `SCREEN_DISTANCE_KM` already). Add `SIM_START_UTC, SIM_END_UTC, PROPAGATION_STEP_SECONDS, PROPAGATION_DAYS` to the `from config import` line and replace the four literal values with the corresponding config constants.
> 

---

---

# 🟠 BUG-29 (NEW) — `sim_utc` vs `sim_time_utc` key mismatch — backend clock events silently ignored by client

**Severity:** 🟠 MEDIUM

**Files:** `server/realtime.py` (emitter) → `web/js/main.js` (listener)

## Root Cause

The server emits a `clock` event with a key named **`sim_utc`**:

```python
# server/realtime.py
sio.emit("clock", {"wall_utc": now, "sim_utc": sim_ref, "note": "connect snapshot"})
```

But the client [Socket.IO](http://Socket.IO) listener in `main.js` looks for the key **`sim_time_utc`**:

```jsx
// web/js/main.js
Astra.socket.on('clock', (p) => {
    if (p && p.sim_time_utc) {   // ← WRONG KEY: server sends "sim_utc", not "sim_time_utc"
        const newD = new Date(p.sim_time_utc);
        if (!isNaN(newD)) {
            simDate = newD;
            Astra.ui.setTime(simDate);
        }
    }
});
```

Since `p.sim_time_utc` is always `undefined` for server-emitted events, the `if` is always **false** and the client sim clock **never updates from any server clock event**. The globe's time display stays stuck at the local JS loop value, completely desynchronised from the backend.

The `socket.js` comment even documents the wrong key, perpetuating the confusion:

```jsx
// socket.js
socket.on('clock', (payload) => {
    // payload example: { sim_time_utc: "..." }  ← comment wrong: server sends sim_utc
    fire('clock', payload);
});
```

The only place `sim_time_utc` IS emitted is the 8%-probability fake client-side tick (which the client receives back from itself via the socket mock path — not from the server).

## Impact

- The Cesium globe time display never syncs to the server sim reference.
- State snapshot on reconnect (BUG-05 related) also fails to update the client clock.
- The backend `_emit_clock_tick` calls every ~25 s are all silently ignored.

## Broken Code

```python
# server/realtime.py — EMITS "sim_utc"
def _emit_clock_tick(sio: SocketIO) -> None:
    ...
    sio.emit("clock", {"wall_utc": now, "sim_utc": sim_ref})   # ← key is "sim_utc"

# also in on_connect:
    sio.emit("clock", {"wall_utc": now, "sim_utc": sim_ref, "note": "connect snapshot"})
```

```jsx
// web/js/main.js — LISTENS FOR "sim_time_utc" (never matches)
Astra.socket.on('clock', (p) => {
    if (p && p.sim_time_utc) {   // ← BUG: wrong key, always undefined
        const newD = new Date(p.sim_time_utc);
```

## Fixed Code

Pick **one** canonical key and apply everywhere. The cleanest fix is to update `main.js` to accept both (backward-compatible):

```jsx
// web/js/main.js — FIXED
Astra.socket.on('clock', (p) => {
    const simStr = p && (p.sim_utc || p.sim_time_utc);  // ← accept both keys
    if (simStr) {
        const newD = new Date(simStr);
        if (!isNaN(newD)) {
            simDate = newD;
            Astra.ui.setTime(simDate);
        }
    }
});
```

And update the `socket.js` comment to reflect the correct key:

```jsx
// socket.js — FIXED comment
socket.on('clock', (payload) => {
    // payload: { wall_utc: "...", sim_utc: "..." }  (from server/realtime.py)
    fire('clock', payload);
});
```

## AI Prompt

> In `server/realtime.py`, the `clock` [Socket.IO](http://Socket.IO) event is emitted with key `"sim_utc"` (in both `_emit_clock_tick` and the `on_connect` snapshot). But in `web/js/main.js`, the socket `'clock'` handler checks `p.sim_time_utc` which is always `undefined` — so the client sim clock never updates from backend events. Fix `main.js` to read `p.sim_utc || p.sim_time_utc`. Also fix the stale comment in `socket.js` that incorrectly documents the payload key as `sim_time_utc`.
> 

---

# ✨ 🔴 BUG-31 (NEW) — `satellite.min.js` is a placeholder stub — ALL 1,500+ catalog objects propagate to the SAME fixed point on the globe

**Severity:** 🔴 CRITICAL (judge-visible — entire catalog stacks at one pixel)

**Files:** `web/assets/satellite.min.js` (stub), `scripts/setup_cesium.sh` (fix), `.github/workflows/ci.yml` (missing step)

## Root Cause

The file `web/assets/satellite.min.js` committed to the repository is **not the real satellite.js library** — it is an intentional placeholder stub:

```jsx
/* PLACEHOLDER for satellite.js@4.1.4 minified */
window.satellite = window.satellite || {
  twoline2satrec: function(l1,l2){ return {no:0.0011}; },  // ← fake satrec, no orbital elements
  propagate: function(rec, d){ return {position: {x:0,y:0,z:6371+400}, velocity:{}}; },  // ← always same point!
  eciToGeodetic: function(p, gmst){ return {longitude:0, latitude:0.7, height:400}; },  // ← 0°E, 40°N, always
  gstime: function(d){ return 0; },  // ← always 0
  degreesLong: function(r){ return (r*180/Math.PI+180)%360-180; },
  degreesLat: function(r){ return r*180/Math.PI; }
};
console.warn('satellite.min.js PLACEHOLDER - replace for real propagation');
```

**Consequence line by line:**

1. `catalog.js:satellite.twoline2satrec(tle1, tle2)` → returns `{no:0.0011}` for every TLE — all 1,500+ satrecs are identical
2. `render.js (worker):satellite.propagate(satrec, date)` → always returns `{position:{x:0, y:0, z:6771}}` regardless of TLE or time
3. `render.js:satellite.eciToGeodetic()` → always returns `{longitude:0, latitude:0.7, height:400}` → **ALL catalog dots appear at 0°E, 40.1°N** (Morocco/Portugal)
4. `render.js:satellite.gstime(d)` → always `0` → Earth's rotation is never applied
5. Hero orbits (`updateHeroOrbit()`) use `satellite.propagate()` too → hero tracks are flat lines at the same point

**The globe shows ~1,500 points stacked on a single pixel over West Africa/Iberia — zero orbital motion.**

## Why It Hasn't Been Caught

The CI workflow (`.github/workflows/ci.yml`) has **no step** to run `scripts/setup_cesium.sh`:

```yaml
# .github/workflows/ci.yml — CURRENT (incomplete)
steps:
  - uses: actions/checkout@v4
  - name: Set up Python ...
  - name: Install dependencies
    run: pip install -r requirements.txt
  - name: Run offline build on golden fixture
    run: python -m astrashield build --fixture data/golden/fixtures
  - name: Run tests
    run: pytest tests/ -q --tb=line
  - name: Verify Iridium-Cosmos ranks #1
    run: python scripts/verify_timeline.py
  # ← NO: ./scripts/setup_cesium.sh step!
  # ← NO: frontend smoke test!
```

CI tests only the Python backend pipeline. The web frontend is never validated. Judges who clone the repo and run `python -m server` without reading BUNDLE_INSTRUCTIONS.txt will see a broken globe.

## The Real Fix (`setup_cesium.sh` + CI step)

The setup script `scripts/setup_cesium.sh` correctly downloads and replaces the stub:

```bash
curl -fL -o "$SAT_FILE" "https://cdn.jsdelivr.net/npm/satellite.js@4.1.4/dist/satellite.min.js"
```

This overwrites the 897-byte stub with the real ~40KB satellite.js. Once replaced, all propagation works correctly.

**Required fixes:**

**Fix A — Add CI step** (add to `.github/workflows/ci.yml`):

```yaml
- name: Fetch satellite.js for web frontend
  run: |
    curl -fL -o web/assets/satellite.min.js \
      https://cdn.jsdelivr.net/npm/satellite.js@4.1.4/dist/satellite.min.js
    wc -c web/assets/satellite.min.js   # sanity: should be ~40000 bytes, not 897
```

**Fix B — Add size check to `setup_cesium.sh`** (after download):

```bash
# After: curl -fL -o "$SAT_FILE" "$SATELLITE_URL"
SAT_SIZE=$(wc -c < "$SAT_FILE")
if [[ "$SAT_SIZE" -lt 10000 ]]; then
  echo "❌ satellite.min.js too small ($SAT_SIZE bytes) — download may have failed or returned the placeholder"
  exit 1
fi
echo "✅ satellite.min.js downloaded: $SAT_SIZE bytes"
```

**Fix C — Improve README prominence** (from BUG-21, but more urgent now):

```markdown
## ⚠️ REQUIRED FIRST STEP: Setup Asset Bundle
Before running, download the Cesium + satellite.js bundle:
```

./scripts/setup_[cesium.sh](http://cesium.sh)   # Linux/macOS

.scriptssetup_[cesium.ps](http://cesium.ps)1  # Windows

```
This downloads ~80 MB of static assets into `web/assets/` (gitignored). Skip this and the globe will show all satellites at the same point.
```

## AI Prompt

> `web/assets/satellite.min.js` is a committed stub (897 bytes) that makes all satellite propagation return the same fixed ECI position — all 1,500+ catalog objects stack at lon=0°, lat=40°N on the Cesium globe. The real satellite.js@4.1.4 (~40 KB) must be downloaded by running `scripts/setup_cesium.sh`, but (1) the CI workflow `.github/workflows/ci.yml` has no step to do this, (2) `setup_cesium.sh` does not size-check the downloaded file, and (3) the README doesn't prominently warn about this required first step. Fix: add a CI step `curl -fL -o web/assets/satellite.min.js https://cdn.jsdelivr.net/npm/satellite.js@4.1.4/dist/satellite.min.js` before the test step; add a `wc -c` size sanity check in `setup_cesium.sh` (stub is 897 bytes, real file is ~40 KB); add a prominent `## ⚠️ REQUIRED FIRST STEP` section to [README.md](http://README.md).
> 

---

# ✨ 🟡 BUG-30 (NEW) — `recommendation.js` passes object to `createGhostOrbit()` instead of number — ghost orbit is invisible (NaN positions)

**Severity:** 🟡 MEDIUM

**Files:** `web/js/recommendation.js` (caller) → `web/js/render.js:createGhostOrbit()` (callee)

## Root Cause

`render.js:createGhostOrbit` signature:

```jsx
// web/js/render.js
function createGhostOrbit(norad, dodgeKm = 10) {
    ...
    const dodge = (dodgeKm || 10) * 0.8;  // ← expects a NUMBER
    const dodgedSamples = eciSamples.map((p, idx) => ({
        x: p.x + dodge * Math.sin(idx / 8),
        ...
    }));
```

But `recommendation.js` calls it with **an object** as the second argument:

```jsx
// web/js/recommendation.js
if (Astra.render.createGhostOrbit) {
    const dodge = { predicted_miss_km: rec.predicted_miss_km || 10 };  // ← OBJECT
    try {
        Astra.render.createGhostOrbit(objId, dodge);   // ← BUG: passes object, not number
    } catch (e) { /* render handles */ }
}
```

Inside `createGhostOrbit`, `(dodgeKm || 10)` evaluates to the object itself (truthy), so:

```jsx
const dodge = { predicted_miss_km: 10 } * 0.8;  // → NaN
```

`NaN` propagates into every `x`, `y`, `z` coordinate of `dodgedSamples`. Cesium silently discards points with `NaN` positions. **The ghost orbit polyline is invisible — the post-maneuver dodge teal line never appears.**

By contrast, `maneuver.js` correctly passes a number:

```jsx
// web/js/maneuver.js — CORRECT
const dodge = (resultData && resultData.predicted_miss_km) || 10;  // ← number
ghost = Astra.render.createGhostOrbit(Number(norad), dodge);       // ← correct
```

## Broken Code

```jsx
// web/js/recommendation.js — BROKEN
if (rec && rec._sim_source === 'POST /api/simulate_maneuver' && Astra.render) {
    const objId = Number(rec.maneuver_object_id);
    if (Astra.render.highlightRisk) {
        Astra.render.highlightRisk(objId, 'low');
    }
    if (Astra.render.createGhostOrbit) {
        const dodge = { predicted_miss_km: rec.predicted_miss_km || 10 };   // ← BUG: object
        try {
            Astra.render.createGhostOrbit(objId, dodge);  // ← BUG: object passed as number
        } catch (e) { /* render handles */ }
    }
}
```

## Fixed Code

```jsx
// web/js/recommendation.js — FIXED
if (rec && rec._sim_source === 'POST /api/simulate_maneuver' && Astra.render) {
    const objId = Number(rec.maneuver_object_id);
    if (Astra.render.highlightRisk) {
        Astra.render.highlightRisk(objId, 'low');
    }
    if (Astra.render.createGhostOrbit) {
        const dodgeKm = Number(rec.predicted_miss_km) || 10;   // ← FIXED: extract number
        try {
            Astra.render.createGhostOrbit(objId, dodgeKm);     // ← FIXED: pass number
        } catch (e) { /* render handles */ }
    }
}
```

## AI Prompt

> In `web/js/recommendation.js`, inside `showRecommendation()`, the call to `Astra.render.createGhostOrbit(objId, dodge)` passes `dodge = { predicted_miss_km: rec.predicted_miss_km || 10 }` — an object. But `render.js:createGhostOrbit(norad, dodgeKm = 10)` expects `dodgeKm` to be a number. The expression `(dodgeKm || 10) * 0.8` becomes `object * 0.8 = NaN`, making all ghost orbit positions `NaN` and the post-maneuver teal polyline invisible. Fix: change `const dodge = { predicted_miss_km: rec.predicted_miss_km || 10 }` to `const dodgeKm = Number(rec.predicted_miss_km) || 10` and update the call to `Astra.render.createGhostOrbit(objId, dodgeKm)`.
> 

---

# ✨ 🟢 BUG-32 (NEW) — `conjunction/__main__.py` hardcodes `"2026-06-12T00:00:00Z"` as `sim_start_utc` fallback instead of `SIM_START_UTC` from config

**Severity:** 🟢 LOW

**File:** `conjunction/__main__.py`

**Function:** `main()`

## Root Cause

```python
# conjunction/__main__.py
from config import (
    R_COARSE_KM, SCREEN_DISTANCE_KM, PROPAGATION_STEP_SECONDS,
    POSITIONS_NPY, VELOCITIES_NPY,
    # ← SIM_START_UTC NOT imported
)

def main(...):
    ...
    sim_start = meta.get("sim_start_utc", "2026-06-12T00:00:00Z")  # ← BUG: hardcoded literal fallback
    step_s = int(meta.get("step_seconds", PROPAGATION_STEP_SECONDS))  # ← correct: uses config
```

Note how `step_s` correctly falls back to the `PROPAGATION_STEP_SECONDS` config constant, but `sim_start` falls back to a hardcoded ISO string `"2026-06-12T00:00:00Z"`. If the sim window is ever changed in `config.py`, the fallback date embedded in event timestamps will lag behind. This affects `time_idx_to_utc()` in `conjunction/events.py` and the `tca_utc` timestamps in all generated events.

## Fixed Code

```python
# conjunction/__main__.py — FIXED
from config import (
    R_COARSE_KM, SCREEN_DISTANCE_KM, PROPAGATION_STEP_SECONDS,
    POSITIONS_NPY, VELOCITIES_NPY,
    SIM_START_UTC,          # ← ADD
)

def main(...):
    ...
    sim_start = meta.get("sim_start_utc", SIM_START_UTC)   # ← FIXED: use config constant
    step_s = int(meta.get("step_seconds", PROPAGATION_STEP_SECONDS))
```

## AI Prompt

> In `conjunction/__main__.py`, the `main()` function reads `sim_start = meta.get("sim_start_utc", "2026-06-12T00:00:00Z")`. The string `"2026-06-12T00:00:00Z"` is a hardcoded literal that should come from config. Add `SIM_START_UTC` to the `from config import` line and change the fallback to `SIM_START_UTC`. Note that `step_s` already correctly uses `PROPAGATION_STEP_SECONDS` from config.
> 

---

# ✨ 🟢 BUG-33 (NEW) — `agent/planner.py:plan_maneuvers()` if/else branches are identical — Pc threshold check is dead code

**Severity:** 🟢 LOW (silent dead code, affects future maintainability)

**File:** `agent/planner.py`

**Function:** `plan_maneuvers()`

## Root Cause

```python
# agent/planner.py
for event in events:
    pc = float(event.get("probability_of_collision", 0.0))
    if pc >= PC_HIGH_RISK:
        # Hybrid path (locked): tools for numbers + trace for narration.
        rec = generate_recommendation(event, catalog)   # ← BUG: same call as else branch
        recommendations.append(rec)
    else:
        # Still emit a MONITOR rec so the UI always has coverage for every event.
        rec = generate_recommendation(event, catalog)   # ← IDENTICAL to if branch
        recommendations.append(rec)
```

Both the `if pc >= PC_HIGH_RISK` branch and the `else` branch call `generate_recommendation(event, catalog)` and append the result. The `if/else` structure is completely redundant. The Pc threshold check is dead code.

**Why this matters:** The clear original intent was:

- `if pc >= PC_HIGH_RISK:` → generate a `MANEUVER` recommendation
- `else:` → generate a `MONITOR` recommendation

But `generate_recommendation()` itself handles the `MANEUVER` vs `MONITOR` logic internally via `compute_cam()`, which reads `pc` from the event. So the outer if/else does nothing different. **The Pc condition in `plan_maneuvers` is permanently bypassed.** Any future developer adding special logic for high-Pc vs low-Pc events in this branch would think the distinction is meaningful, but it isn’t.

## Fixed Code

```python
# agent/planner.py — FIXED
for event in events:
    # generate_recommendation internally handles MANEUVER vs MONITOR via compute_cam()
    # No need for outer Pc check — the distinction lives in tools.py:compute_cam()
    rec = generate_recommendation(event, catalog)   # ← FIXED: simplified, no dead if/else
    recommendations.append(rec)
```

Alternatively, if a future developer wants to skip MONITOR recommendations from the output:

```python
for event in events:
    pc = float(event.get("probability_of_collision", 0.0))
    if pc >= PC_HIGH_RISK:
        rec = generate_recommendation(event, catalog)
        recommendations.append(rec)
    # else: omit low-Pc events from recommendations (high-risk only output)
```

## AI Prompt

> In `agent/planner.py:plan_maneuvers()`, the `for event in events` loop has an `if pc >= PC_HIGH_RISK: ... else: ...` where both branches call `generate_recommendation(event, catalog)` and append the result — they are identical. The Pc threshold condition is dead code. Simplify: remove the `if pc >= PC_HIGH_RISK` check and the `else` clause, keeping just `rec = generate_recommendation(event, catalog); recommendations.append(rec)` in the loop body. Add a comment explaining that `generate_recommendation()` internally delegates to `compute_cam()` which handles the MANEUVER vs MONITOR decision.
> 

---

# ✨ 🟡 BUG-34 (NEW) — `agent/tools.py:_select_maneuver_object()` uses `next(iter(DEMO_FORCED_NORADS))` — undefined Python set iteration order

**Severity:** 🟡 MEDIUM

**File:** `agent/tools.py`

**Function:** `_select_maneuver_object()`

## Root Cause

The last-resort fallback in `_select_maneuver_object()` uses:

```python
return next(iter(DEMO_FORCED_NORADS))  # golden Iridium-33 fallback (from config DEMO_FORCED_NORADS)
```

`DEMO_FORCED_NORADS = {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}` is a Python **set**. Sets are **unordered** — `next(iter(set))` yields an element in hash-table bucket order, which is **not defined by the language spec** and can vary between Python versions, hash seeds, and platforms. The comment says "golden Iridium-33 fallback" but the function could equally return COSMOS-2251 (22675) instead of IRIDIUM-33 (24946).

In CPython 3.11 with `{24946, 22675}`: `24946 % 8 = 2` and `22675 % 8 = 3`, so slot 2 (24946) is visited first and IRIDIUM-33 is returned. But this depends on the internal table size (8 for a 2-element set), which is an implementation detail. A future Python version or a different platform could change this ordering silently.

Although this fallback only activates when both `primary` and `secondary` are `None` (rare edge case), it still creates a latent correctness hazard — and the misleading comment makes it worse.

## Broken Code

```python
# agent/tools.py — _select_maneuver_object()
def _select_maneuver_object(event: dict, catalog: list[dict]) -> int:
    prim = event.get("primary")
    sec = event.get("secondary")
    ...
    if prim is not None:
        return int(prim)
    if sec is not None:
        return int(sec)
    return next(iter(DEMO_FORCED_NORADS))  # ← BUG: set iteration order undefined
                                           # Comment says Iridium-33 but could be COSMOS
```

## Fixed Code

```python
# agent/tools.py — FIXED
try:
    from config import PC_HIGH_RISK, SCREEN_DISTANCE_KM, DEMO_FORCED_NORADS, IRIDIUM_33_NORAD
except ImportError:
    ...
    from config import PC_HIGH_RISK, SCREEN_DISTANCE_KM, DEMO_FORCED_NORADS, IRIDIUM_33_NORAD

def _select_maneuver_object(event: dict, catalog: list[dict]) -> int:
    ...
    if prim is not None:
        return int(prim)
    if sec is not None:
        return int(sec)
    return IRIDIUM_33_NORAD  # ← FIXED: explicit constant, not set iteration
```

## AI Prompt

> In `agent/tools.py:_select_maneuver_object()`, the last-resort fallback `return next(iter(DEMO_FORCED_NORADS))` iterates over a Python set, which has undefined order. The comment says "golden Iridium-33 fallback" but Python sets do not guarantee iteration order. Fix: add `IRIDIUM_33_NORAD` to both `from config import` lines (try and except branches), then replace `return next(iter(DEMO_FORCED_NORADS))` with `return IRIDIUM_33_NORAD`.
> 

---

# ✨ 🟢 BUG-35 (NEW) — `rotator_controller.ino:homePosition()` sends two serial responses — `"OK HOME"` poisons next command's readline buffer

**Severity:** 🟢 LOW (hardware firmware; not tested in CI)

**File:** `hardware/firmware/rotator_controller.ino`

**Function:** `homePosition()`

## Root Cause

`homePosition()` calls `moveTo(90.0, 90.0)` which already prints a response:

```cpp
void moveTo(float az, float el) {
    ...
    Serial.print("OK ");
    Serial.print(az, 1);      // prints "OK 90.0 "
    Serial.println(el, 1);   // prints "90.0\n"  ← FIRST response
}
```

Then `homePosition()` also prints:

```cpp
void homePosition() {
    moveTo(90.0, 90.0);         // ← prints "OK 90.0 90.0\n"
    Serial.println("OK HOME");  // ← prints "OK HOME\n"  ← SECOND response
}
```

The protocol documentation says `"H" → reply "OK HOME"`, but the implementation sends **two** lines. The Python `serial_link.py:send_command()` reads exactly one line with `readline()`:

```python
raw = self._ser.readline()  # reads "OK 90.0 90.0" (the FIRST line)
```

The second `"OK HOME\n"` remains in the Arduino's serial TX buffer. The **next** command's `readline()` reads `"OK HOME"` instead of the actual response — corrupting all subsequent command acknowledgements. After any `H` command, the rotor serial communication is permanently off-by-one.

## Broken Code

```cpp
// hardware/firmware/rotator_controller.ino
void homePosition() {
    moveTo(90.0, 90.0);         // ← ALREADY prints "OK 90.0 90.0\n"
    Serial.println("OK HOME");  // ← BUG: second response; poisons next readline
}
```

## Fixed Code

**Option A — Don't call moveTo(); send only the protocol-defined response:**

```cpp
// hardware/firmware/rotator_controller.ino — FIXED (Option A)
void homePosition() {
    // Home servo positions without calling moveTo() which would send a response
    attachServos();
    azServo.write(90);
    elServo.write(90);
    delay(300);
    Serial.println("OK HOME");  // ← ONLY one response: matches protocol
}
```

**Option B — Call moveTo() and remove the extra println:**

```cpp
// hardware/firmware/rotator_controller.ino — FIXED (Option B)
void homePosition() {
    moveTo(90.0, 90.0);  // sends "OK 90.0 90.0" — matches one-response-per-command protocol
    // Serial.println("OK HOME");  ← REMOVED: moveTo already sent a response
}
```

**Note:** Option A is safer since `moveTo()` currently sends `"OK az el"` not `"OK HOME"`. If the protocol requires exactly `"OK HOME"` as the response to `H`, use Option A.

## AI Prompt

> In `hardware/firmware/rotator_controller.ino`, `homePosition()` calls `moveTo(90.0, 90.0)` (which already prints `"OK 90.0 90.0\n"`) and then also prints `Serial.println("OK HOME")`. This sends two serial response lines. The Python `serial_link.py:send_command()` reads only one line with `readline()` — so `"OK HOME"` stays in the buffer and will be read as the response to the **next** serial command, corrupting all subsequent acknowledgements. Fix: either (a) replace the `moveTo()` call with direct servo writes and keep only `Serial.println("OK HOME")`, or (b) remove the extra `Serial.println("OK HOME")` and let `moveTo()` supply the single response. One response per command.
> 

---

# Complete Summary Table

| ID | ✨ New? | Severity | File | One-Line Description | Breaks Runtime? |
| --- | --- | --- | --- | --- | --- |
| BUG-01 |  | 🔴 CRITICAL | ingest/[celestrak.py](http://celestrak.py) | CelesTrak URLs have literal { } — live ingest broken | Yes |
| BUG-02 |  | 🔴 CRITICAL | propagate/[propagate.py](http://propagate.py)  • test | ISS speed check uses position norm (~6778km) not velocity (~7.66km/s) | Silent — always false WARNING |
| BUG-03 |  | 🟠 HIGH | server/**main**.py | All 9 server URL prints show {http://...}:5000 with literal braces | Cosmetic |
| BUG-04 |  | 🟠 HIGH | [config.py](http://config.py) | File starts with UTF-8 BOM — breaks grep, sed, Windows Python | Risk on strict tools |
| BUG-05 | ✨ | 🟠 HIGH | server/[realtime.py](http://realtime.py) | on_connect uses sio.emit() (all clients) instead of emit() (this client) | Yes — event storms on reconnect |
| BUG-06 | ✨ | 🟠 HIGH | web/js/main.js + server/[timeline.py](http://timeline.py) | state_summary handler reads s.catalog_count but server sends s.num_catalog | HUD catalog count never updates |
| BUG-07 | ✨ | 🟠 HIGH | web/js/render.js | BlendOption.OPAQUE disables translucency — hero orbit alpha rendering broken | Visual — hero orbits may not render |
| BUG-08 | ✨ | 🟡 MEDIUM | web/js/render.js | Single pendingWorkerResolve slot — race condition at 12Hz | Intermittent visual glitch |
| BUG-09 | ✨ | 🟡 MEDIUM | sdr/[passes.py](http://passes.py) | TLE NORAD substring match can return wrong satellite TLE | Wrong pass predictions |
| BUG-10 | ✨ | 🟡 MEDIUM | agent/[maneuver.py](http://maneuver.py) | Inline rationale fallback: len(rationale)<20 never true — dead code | Non-golden events get generic rationale |
| BUG-11 | ✨ | 🟡 MEDIUM | ml/[score.py](http://score.py) | compute_metrics has hardcoded {24946,22675} NORAD literals | No — but breaks config contract |
| BUG-12 | ✨ | 🟡 MEDIUM | ml/**main**.py | Hardcoded NORAD literals in success/warning print check | No |
| BUG-13 | ✨ | 🟡 MEDIUM | scripts/verify_[timeline.py](http://timeline.py) | CI gate defines IRIDIUM_33=24946 locally instead of importing from config | CI gate silently wrong if IDs change |
| BUG-14 |  | 🟡 MEDIUM | astrashield/[pipeline.py](http://pipeline.py) | 7+ hardcoded NORAD literals in _ensure_golden + verify | No |
| BUG-15 |  | 🟡 MEDIUM | conjunction/[validate.py](http://validate.py) | Module-level IRIDIUM/COSMOS literal assignments bypass config | No |
| BUG-16 |  | 🟡 MEDIUM | agent/[maneuver.py](http://maneuver.py) | Last-resort fallback returns raw int 24946 instead of config constant | No |
| BUG-17 |  | 🟡 MEDIUM | ingest/**main**.py | Skeleton timeline config uses hardcoded 1e-4 and 5.0 instead of config imports | No |
| BUG-18 |  | 🟡 MEDIUM | sdr/[decode.py](http://decode.py) | mkdir() runs at module import time — wrong-location dirs in CI | Creates dirs in wrong CWD |
| BUG-19 |  | 🟢 LOW | ingest/[celestrak.py](http://celestrak.py) | except clause lists Exception after specific subtypes (redundant) | No |
| BUG-20 |  | 🟢 LOW | graphify-out/ | Junk directory still git-tracked despite .gitignore | No |
| BUG-21 |  | 🟠 HIGH judges | [README.md](http://README.md) | README is v0 placeholder — missing all 9 phases | Judge impact only |
| BUG-22 | ✨ | 🟢 LOW | server/[timeline.py](http://timeline.py) | load_timeline() reads disk on every API call — no caching | Performance only |
| BUG-23 | ✨ | 🟠 HIGH | web/js/render.js | hero entity position guard `if (entity.position)` always false — heroes frozen at globe center | Yes — hero sats never move |
| BUG-24 | ✨ | 🔴 CRITICAL | web/js/render.js | Blob Worker importScripts('assets/satellite.min.js') uses relative URL — satellite.js never loads, globe shows ZERO sats | Yes — empty globe |
| BUG-25 | ✨ | 🟡 MEDIUM | server/[api.py](http://api.py) | simulate_maneuver worker catches only 4 exception types — silently drops errors | Silent failure on unknown exceptions |
| BUG-26 | ✨ | 🟡 MEDIUM | sdr/**init**.py | Unconditionally imports [decode.py](http://decode.py) at package level — forces mkdir() on every server start | Creates dirs in wrong CWD |
| BUG-27 | ✨ | 🟠 HIGH | agent/[trace.py](http://trace.py) | sorted(DEMO_FORCED_NORADS) assigns _irid=22675 (COSMOS!) — NORAD IDs swapped in rationale shown to judges | Wrong data shown to judges |
| BUG-28 | ✨ | 🟡 MEDIUM | astrashield/[pipeline.py](http://pipeline.py) | _write_skeleton_with_catalog() hardcodes sim window dates instead of SIM_START_UTC / SIM_END_UTC from config | Meta mismatch when config dates change |
| BUG-29 | ✨ | 🟠 MEDIUM | server/[realtime.py](http://realtime.py)  • web/js/main.js | Server emits `sim_utc` but client reads `sim_time_utc` — client sim clock never syncs to backend | Globe time permanently desynced |
| BUG-30 | ✨ | 🟡 MEDIUM | web/js/recommendation.js | createGhostOrbit() called with object {predicted_miss_km:…} instead of number — NaN positions, ghost orbit invisible | Post-maneuver teal orbit never appears |
| BUG-31 | ✨ | 🔴 CRITICAL | web/assets/satellite.min.js • ci.yml | satellite.min.js is a placeholder stub — all 1,500+ catalog objects propagate to same fixed point; CI has no setup step | Yes — entire catalog stacks at one pixel |
| BUG-32 | ✨ | 🟢 LOW | conjunction/**main**.py | sim_start_utc fallback is hardcoded "2026-06-12T00:00:00Z" instead of SIM_START_UTC from config | Wrong timestamps if config date changes |
| BUG-33 | ✨ | 🟢 LOW | agent/[planner.py](http://planner.py) | if/else branches in plan_maneuvers() are identical — Pc threshold check is dead code | No — but misleads future developers |
| BUG-34 | ✨ | 🟡 MEDIUM | agent/[tools.py](http://tools.py) | _select_maneuver_object() uses next(iter(DEMO_FORCED_NORADS)) — undefined set order; comment says "Iridium-33 fallback" but could return COSMOS-2251 | Rarely — only when both primary and secondary are None |
| BUG-35 | ✨ | 🟢 LOW | hardware/firmware/rotator_controller.ino | homePosition() calls moveTo() (prints "OK az el") then also prints "OK HOME" — two responses sent, readline() reads only first, "OK HOME" poisons next command's buffer | Yes — rotor serial commands desync after any H command |

---

## Recommended Fix Order

1. **BUG-01** — CelesTrak URL f-string fix *(2 lines, unblocks all live ingest)*
2. **BUG-02** — `validate_iss_sanity` velocity parameter + test fix *(5 lines)*
3. **BUG-03** — Server banner URL f-string fix *(9 lines, first thing judges see)*
4. **BUG-04** — Strip BOM from [config.py](http://config.py) *(1 shell command)*
5. **BUG-05** ✨ — `on_connect` use `emit()` not `sio.emit()` *(1-import + 5 renames)*
6. **BUG-06** ✨ — `main.js` socket state_summary key fix: `catalog_count` → `num_catalog` *(1 line)*
7. **BUG-07** ✨ — `render.js` BlendOption fix *(1 line)*
8. **BUG-21** — Rewrite [README.md](http://README.md) *(biggest judge impact)*
9. **BUG-08** ✨ — Worker race condition Map fix *(~15 lines)*
10. **BUG-09** ✨ — SDR TLE NORAD positional match *(3 lines)*
11. **BUG-10** ✨ — Dead code rationale condition fix *(1 line)*
12. **BUG-11 → BUG-17** — All remaining config literal replacements *(global find-replace)*
13. **BUG-27** ✨ — Fix NORAD ID swap in agent/[trace.py](http://trace.py) (judges see wrong IDs)
14. **BUG-24** ✨ — Fix blob Worker absolute URL for satellite.js *(1 line — biggest visual fix)*
15. **BUG-23** ✨ — Fix hero entity position guard in render.js *(2 lines)*
16. **BUG-29** ✨ — Fix sim_utc vs sim_time_utc key mismatch in main.js *(1 line)*
17. **BUG-25** ✨ — Broaden simulate_maneuver except clause *(1 line)*
18. **BUG-26** ✨ — Remove unconditional decode import from sdr/**init**.py
19. **BUG-28** ✨ — Add SIM_START/END_UTC to [pipeline.py](http://pipeline.py) skeleton config
20. **BUG-30** ✨ — Fix `recommendation.js` ghost orbit type mismatch *(1 line)*
21. **BUG-31** ✨ — Add `curl satellite.js` step to CI + size check in setup_[cesium.sh](http://cesium.sh) + README warning *(3 files, ~5 lines each)*
22. **BUG-32** ✨ — Add `SIM_START_UTC` to conjunction/**main**.py import *(1 line)*
23. **BUG-33** ✨ — Remove dead if/else in agent/[planner.py](http://planner.py) *(3 lines removed)*
24. **BUG-18 → BUG-20, BUG-22** — Cleanup / performance


After all the bugs have been fixed, here is the updated bug report:Download the two required offline asset libraries for the AstraShield web frontend and place them at the correct paths relative to the repository root.
1. satellite.js v4.1.4
- Download URL: https://cdn.jsdelivr.net/npm/satellite.js@4.1.4/dist/satellite.min.js
- Save to: web/assets/satellite.min.js (overwrite the existing placeholder)
- Verify the downloaded file is larger than 10,000 bytes (the placeholder is only 897 bytes — if the result is smaller, the download failed)
2. CesiumJS v1.117
- Download URL: https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium.zip
- Extract the zip so that the Cesium/ subfolder ends up at: web/assets/cesium/Build/Cesium/
- After extraction, the following paths must exist:
- web/assets/cesium/Build/Cesium/Cesium.js
- web/assets/cesium/Build/Cesium/Widgets/widgets.css
- web/assets/cesium/Build/Cesium/Assets/Textures/NaturalEarthII/ (imagery tiles)
- web/assets/cesium/Build/Cesium/Workers/ (web workers)
- Delete the zip after extraction
Do not modify any other files. After completing both downloads, confirm the file sizes of satellite.min.js and Cesium.js.
