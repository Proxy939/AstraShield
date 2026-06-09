# AstraShield v4 — Ultra-Deep Scan Bug Report (All Files, Line-by-Line)

# AstraShield v4 — Ultra-Deep Scan Bug Report

### Every file read line-by-line across all 95+ source files

---

<aside>
🔬

**Scan scope:** 100% of files — Python (ingest, propagate, conjunction, ml, agent, server, sdr, astrashield, tests, scripts), JavaScript (all 7 web/js modules), HTML, CSS, Arduino `.ino`, CI YAML, requirements.txt, .gitignore, fixtures, golden JSON, KiCad schematic, hardware READMEs, docs.

**Results:** 3 bugs still present from prior reports + 5 previously-found new bugs still unfixed + **6 brand-new bugs never previously reported**.

</aside>

---

## Severity Legend

| Badge | Meaning |
| --- | --- |
| 🔴 CRITICAL | Breaks runtime / data corruption |
| 🟠 HIGH | Wrong output / feature broken / visible to judges |
| 🟡 MEDIUM | Silent error / dead code / logic mismatch |
| 🟢 LOW | Style / maintenance / config hygiene |

---

# 🔴 BUG-01 — CelesTrak URLs broken (STILL PRESENT)

**File:** `ingest/celestrak.py` · **Lines:** 91, 98 · **Severity:** 🔴 CRITICAL

## Root Cause

In Python f-strings,  and  produce literal `{` and `}` characters. Both `fetch_group()` and `fetch_catnr()` wrap the entire URL in `...`, making every URL render as `{https://celestrak.org/...}&FORMAT=tle` — an invalid schema. `requests.get()` raises `MissingSchema` immediately. **Live ingest is 100% broken without a pre-populated cache.**

## Broken Code

```python
# ingest/celestrak.py — BROKEN
def fetch_group(group: str) -> list:
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?GROUP={group}}}&FORMAT=tle"  # ← BUG

def fetch_catnr(norad: int) -> list:
    url = f"{{https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}}}&FORMAT=tle"  # ← BUG
```

## Fixed Code

```python
# ingest/celestrak.py — FIXED
def fetch_group(group: str) -> list:
    url = f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle"  # ← FIXED

def fetch_catnr(norad: int) -> list:
    url = f"https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=tle"  # ← FIXED
```

## AI Prompt

> In `ingest/celestrak.py`, functions `fetch_group` (line 91) and `fetch_catnr` (line 98) build CelesTrak URLs using Python f-strings but wrap the entire URL in double curly braces `...`. In f-strings  and  are escape sequences for literal brace characters, so the URL becomes `{https://celestrak.org/...}&FORMAT=tle` which is invalid and causes `requests.MissingSchema`. Fix both by removing the outer double braces: change `f"{{https://celestrak.org/NORAD/elements/gp.php?GROUP={group}}}&FORMAT=tle"` to `f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle"` and similarly for `fetch_catnr`.
> 

---

# 🔴 BUG-03 — Server startup prints broken URLs (STILL PRESENT)

**File:** `server/__main__.py` · **Lines:** 46–60 · **Severity:** 🔴 HIGH

## Root Cause

Nine `print()` statements use `{{http://{host}}}:{port}` — the outer  and  produce literal braces, so the console shows `{http://127.0.0.1}:5000/api/health` instead of `http://127.0.0.1:5000/api/health`. The server still runs correctly but all printed endpoint URLs are malformed.

## Broken Code

```python
# server/__main__.py — BROKEN (9 occurrences)
print(f"  GET  {{http://{host}}}:{port}/api/health")    # prints: {http://127.0.0.1}:5000/api/health
print(f"  GET  {{http://{host}}}:{port}/api/catalog")   # prints: {http://127.0.0.1}:5000/api/catalog
# ... 7 more identical patterns
```

## Fixed Code

```python
# server/__main__.py — FIXED
print(f"  GET  http://{host}:{port}/api/health")
print(f"  GET  http://{host}:{port}/api/catalog")
print(f"  GET  http://{host}:{port}/api/events")
print(f"  GET  http://{host}:{port}/api/events/<id>")
print(f"  GET  http://{host}:{port}/api/recommendations")
print(f"  GET  http://{host}:{port}/api/sdr/passes")
print(f"  POST http://{host}:{port}/api/simulate_maneuver")
print(f"  {{http://{host}:{port}/   (will serve web/index.html...)}}")  # Only this one needs literal braces
print(f"Starting on http://{host}:{port} ... (Ctrl+C to stop)")
```

## AI Prompt

> In `server/__main__.py`, lines 46–60, all 9 `print()` statements use the pattern `{{http://{host}}}:{port}` in f-strings. The double braces  and  produce literal `{` and `}` characters, so every printed URL shows as `{http://127.0.0.1}:5000/...` instead of `http://127.0.0.1:5000/...`. Fix all 9 occurrences by removing the outer double-brace wrappers: change `{{http://{host}}}:{port}` to `http://{host}:{port}` throughout the `main()` function's print block.
> 

---

# 🟡 BUG-20 — `graphify-out/` committed despite being gitignored (STILL PRESENT)

**File:** `.gitignore` line 57 + `graphify-out/AUDIT_BUGFIXES_UPDATE.md` · **Severity:** 🟡 MEDIUM

## Root Cause

`.gitignore` explicitly lists `graphify-out/` (line 57) as a file that must never be committed. However `graphify-out/AUDIT_BUGFIXES_UPDATE.md` exists in the committed repository. This suggests it was added to git before the gitignore rule was in place, or added with `--force`. It exposes internal AI-tooling notes to the public repo.

## Fixed Code

```bash
# Run from repo root
git rm --cached graphify-out/AUDIT_BUGFIXES_UPDATE.md
git commit -m "chore: remove accidentally committed graphify-out artifact"
```

## AI Prompt

> The file `graphify-out/AUDIT_BUGFIXES_UPDATE.md` is committed in the repository even though `.gitignore` line 57 lists `graphify-out/` as ignored. Remove it from git tracking with `git rm --cached graphify-out/AUDIT_BUGFIXES_UPDATE.md`, then commit the change. Do not delete the file itself from disk — just untrack it.
> 

---

# 🔴 NEW-BUG-36 — `sdr/passes.py` except fallback missing `EARTH_RADIUS_KM` and `SIM_START_UTC`

**File:** `sdr/passes.py` · **Lines:** 48–62 vs 163, 283 · **Severity:** 🔴 CRITICAL

## Root Cause

The `try/except ImportError` block (lines 36–62) imports `EARTH_RADIUS_KM` and `SIM_START_UTC` from config in the `try` branch, but **neither is set in the `except` fallback**. If config import fails, `EARTH_RADIUS_KM` (used at L163 in `_elevation_at()`) and `SIM_START_UTC` (used at L283 in `get_predicted_passes()`) will raise `NameError` at runtime.

## Broken Code

```python
# sdr/passes.py — BROKEN
try:
    from config import (
        EARTH_RADIUS_KM,      # ← imported in try
        SDR_MIN_ELEVATION_DEG,
        SDR_OBSERVER_ALT_KM,
        SDR_OBSERVER_LAT_DEG,
        SDR_OBSERVER_LON_DEG,
        SDR_PREDICT_DAYS,
        SDR_PREDICT_STEP_SEC,
        SDR_TARGETS,
        SIM_START_UTC,        # ← imported in try
    )
except ImportError as exc:
    print(f"[sdr/passes] config import failed, using hard defaults: {exc}")
    SDR_OBSERVER_LAT_DEG = 28.6139
    SDR_OBSERVER_LON_DEG = 77.2090
    SDR_OBSERVER_ALT_KM = 0.0
    SDR_MIN_ELEVATION_DEG = 20.0
    SDR_PREDICT_DAYS = 3
    SDR_PREDICT_STEP_SEC = 30
    SDR_TARGETS = [...]      # ← EARTH_RADIUS_KM and SIM_START_UTC MISSING!
```

## Fixed Code

```python
except ImportError as exc:
    print(f"[sdr/passes] config import failed, using hard defaults: {exc}")
    SDR_OBSERVER_LAT_DEG = 28.6139
    SDR_OBSERVER_LON_DEG = 77.2090
    SDR_OBSERVER_ALT_KM = 0.0
    SDR_MIN_ELEVATION_DEG = 20.0
    SDR_PREDICT_DAYS = 3
    SDR_PREDICT_STEP_SEC = 30
    EARTH_RADIUS_KM = 6378.137          # ← ADDED
    SIM_START_UTC = "2026-06-12T00:00:00Z"  # ← ADDED
    SDR_TARGETS = [
        {"name": "NOAA-19", "norad": 28654, "freq_mhz": 137.100, "mode": "APT"},
        {"name": "NOAA-15", "norad": 25338, "freq_mhz": 137.620, "mode": "APT"},
        {"name": "METEOR-M2", "norad": 40069, "freq_mhz": 137.100, "mode": "LRPT"},
        {"name": "ISS (ZARYA)", "norad": 25544, "freq_mhz": 145.800, "mode": "FM"},
    ]
```

## AI Prompt

> In `sdr/passes.py`, the `try/except ImportError` block (lines 36–62) imports `EARTH_RADIUS_KM` and `SIM_START_UTC` from config in the `try` branch, but the `except` fallback does not define them. Both are used later: `EARTH_RADIUS_KM` at line 163 inside `_elevation_at()` and `SIM_START_UTC` at line 283 inside `get_predicted_passes()`. If the config import fails, both raise `NameError`. Fix by adding both to the except fallback: `EARTH_RADIUS_KM = 6378.137` and `SIM_START_UTC = "2026-06-12T00:00:00Z"`.
> 

---

# 🟡 NEW-BUG-37 — `conjunction/events.py` unused `defaultdict` import

**File:** `conjunction/events.py` · **Line:** 10 · **Severity:** 🟢 LOW

## Root Cause

`from collections import defaultdict` is imported at line 10 but never used anywhere in the file. The `pair_to_best` dictionary is a plain `dict`, not a `defaultdict`.

## Broken Code

```python
# conjunction/events.py — line 10
from collections import defaultdict  # ← UNUSED — never referenced below
```

## Fixed Code

```python
# Remove the import entirely:
# from collections import defaultdict   ← deleted
```

## AI Prompt

> In `conjunction/events.py` line 10, `from collections import defaultdict` is imported but never used anywhere in the file. Remove this unused import.
> 

---

# 🟡 NEW-BUG-38 — `ml/features.py` unused `RISK_XGB_MODEL` import

**File:** `ml/features.py` · **Line:** 15 · **Severity:** 🟢 LOW

## Root Cause

`from config import RISK_XGB_MODEL` is imported at line 15 with the comment `# only for reference; not numeric`. However `RISK_XGB_MODEL` is never referenced anywhere in the file. The comment admits it's unused.

## Broken Code

```python
# ml/features.py — line 15
from config import RISK_XGB_MODEL  # only for reference; not numeric  ← UNUSED
```

## Fixed Code

```python
# Remove the import — RISK_XGB_MODEL is not used by feature extraction
# from config import RISK_XGB_MODEL   ← deleted
```

## AI Prompt

> In `ml/features.py` line 15, `from config import RISK_XGB_MODEL` is imported with a comment saying it's only for reference, but it is never actually used anywhere in the file. Remove this unused import.
> 

---

# 🟡 NEW-BUG-39 — `ml/baseline_pc.py` unused `PC_HIGH_RISK` import

**File:** `ml/baseline_pc.py` · **Line:** 18 · **Severity:** 🟢 LOW

## Root Cause

`from config import PC_HIGH_RISK` is imported at line 18 with the comment `# not used directly here`. Indeed, `PC_HIGH_RISK` is never referenced anywhere in `baseline_pc.py`. The module only uses `HARD_BODY_RADIUS_KM`, `TYPE_SIGMA_KM`, and `DEFAULT_SIGMA_KM`.

## Broken Code

```python
# ml/baseline_pc.py — line 18
from config import PC_HIGH_RISK  # not used directly here  ← UNUSED
```

## Fixed Code

```python
# Remove the unused import:
# from config import PC_HIGH_RISK   ← deleted
```

## AI Prompt

> In `ml/baseline_pc.py` line 18, `from config import PC_HIGH_RISK` is imported but never used anywhere in the file (the comment even says "not used directly here"). Remove this unused import.
> 

---

# 🟢 NEW-BUG-41 — `config.py` dead constant `INCLINATION_FILTER_DEG`

**File:** `config.py` · **Line:** 8 · **Severity:** 🟢 LOW

## Root Cause

`INCLINATION_FILTER_DEG = 5.0` is defined in `config.py` but never imported or used by any other module in the codebase. The architectural design doc explicitly states inclination is an "analysis facet only (NOT a hard cull)" — which explains why it was never wired into production logic. It is purely dead configuration.

## Broken Code

```python
# config.py — line 8
INCLINATION_FILTER_DEG = 5.0  # ← Never imported by any module
```

## Fixed Code

```python
# Option A: Remove the dead constant
# INCLINATION_FILTER_DEG = 5.0   ← deleted

# Option B: Add a comment clarifying it is intentionally unused:
INCLINATION_FILTER_DEG = 5.0  # Analysis facet only; not used as hard cull per design doc §2
```

## AI Prompt

> In `config.py` line 8, `INCLINATION_FILTER_DEG = 5.0` is defined but never imported or used by any other module. The architectural design explicitly states inclination is not a hard cull. Either remove the dead constant or add a clear comment explaining it is intentionally unused (analysis facet only, per docs/[architectural-design.md](http://architectural-design.md) §2).
> 

---

# 🟡 NEW-BUG-42 ✨ — `web/js/events.js` dead constant `DEMO_PC_HIGH_RISK`

**File:** `web/js/events.js` · **Lines:** 17–18 · **Severity:** 🟢 LOW · **NEW in this scan**

## Root Cause

Line 17 defines `const PC_HIGH_RISK = 1e-4` and line 18 immediately creates a redundant alias `const DEMO_PC_HIGH_RISK = PC_HIGH_RISK`. The alias `DEMO_PC_HIGH_RISK` is never referenced anywhere else in the file — only `PC_HIGH_RISK` is used at line 46 for risk color bucketing. The alias is dead code.

## Broken Code

```jsx
// web/js/events.js — lines 17-18
const PC_HIGH_RISK = 1e-4;
const DEMO_PC_HIGH_RISK = PC_HIGH_RISK;  // ← NEVER USED — dead alias
```

## Fixed Code

```jsx
// Remove the unused alias:
const PC_HIGH_RISK = 1e-4;
// const DEMO_PC_HIGH_RISK = PC_HIGH_RISK;  ← deleted
```

## AI Prompt

> In `web/js/events.js` lines 17–18, `const PC_HIGH_RISK = 1e-4` is defined, then immediately `const DEMO_PC_HIGH_RISK = PC_HIGH_RISK` is defined as an alias. The alias `DEMO_PC_HIGH_RISK` is never used anywhere in the file — only `PC_HIGH_RISK` is referenced (at line 46). Remove the dead alias `const DEMO_PC_HIGH_RISK = PC_HIGH_RISK`.
> 

---

# 🟡 NEW-BUG-43 ✨ — `ml/train.py` silent data leakage when events < 5

**File:** `ml/train.py` · **Lines:** 50–55 · **Severity:** 🟡 MEDIUM · **NEW in this scan**

## Root Cause

When `len(X) < 5`, the code sets `X_train = X, X_val = X, y_train = y, y_val = y` — the training and validation sets are **identical**. The validation MSE is then computed on the same data the model was trained on, producing artificially perfect metrics. For the golden 3-object fixture (which produces only 0–2 events), this path is always taken, making all reported validation scores meaningless. No warning is emitted.

## Broken Code

```python
# ml/train.py — lines 50-55
if len(X) >= 5:
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.25, random_state=random_state
    )
else:
    X_train, X_val, y_train, y_val = X, X, y, y  # ← train == val: data leakage, no warning
```

## Fixed Code

```python
if len(X) >= 5:
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.25, random_state=random_state
    )
else:
    # Too few events for a true train/val split — use all data for training;
    # validation metrics will mirror training (no hold-out possible at this scale).
    print(f"[train] WARNING: only {len(X)} events — using same data for train+val (no hold-out). Metrics not reliable.")
    X_train, X_val, y_train, y_val = X, X, y, y
```

## AI Prompt

> In `ml/train.py` lines 50–55, when `len(X) < 5`, both training and validation sets are set to the same data (`X_train = X_val = X`). This causes silent data leakage — validation MSE is computed on training data and appears perfect. No warning is emitted. Fix by adding a `print()` warning that clearly states: validation metrics are unreliable when training on fewer than 5 events because there is no separate hold-out set. The assignment `X_train, X_val, y_train, y_val = X, X, y, y` can remain (there is no alternative with < 5 samples) but the silence is the bug.
> 

---

# 🟡 NEW-BUG-44 ✨ — `agent/planner.py` `use_live_llm=True` silently ignored

**File:** `agent/planner.py` · **Lines:** 51–57 · **Severity:** 🟡 MEDIUM · **NEW in this scan**

## Root Cause

The `plan_maneuvers()` function accepts a `use_live_llm` flag documented as a hook for interactive narration. When `use_live_llm=True` is passed, the body is a `pass` — no warning is logged, no exception is raised, and execution silently falls through to the deterministic rule-based path. A developer who passes `True` will receive rule-based output with no indication that LLM was not used.

## Broken Code

```python
# agent/planner.py — lines 51-57
def plan_maneuvers(timeline, use_live_llm=False):
    if use_live_llm:
        # ...comment about what would happen...
        pass  # ← silent no-op; caller gets rule-based output with no warning
    # deterministic path follows...
```

## Fixed Code

```python
def plan_maneuvers(timeline, use_live_llm=False):
    if use_live_llm:
        # Live LLM is intentionally disabled in the offline build path.
        # The rule-based+trace deterministic implementation is always used here.
        print("[planner] WARNING: use_live_llm=True was passed but live LLM is disabled "
              "in the build path (see architectural-design.md §6). "
              "Using deterministic rule-based+trace planner.")
    # deterministic path always taken:
```

## AI Prompt

> In `agent/planner.py` lines 51–57, `if use_live_llm: pass` silently ignores the flag with no log or warning. A caller passing `use_live_llm=True` receives deterministic rule-based output with no indication the LLM path was skipped. Add a `print()` warning inside the `if use_live_llm:` block that clearly states the live LLM is disabled in the build path and the rule-based planner is being used instead.
> 

---

# 🟢 NEW-BUG-45 ✨ — All test files contain large blocks of unused config imports

**Files:** `tests/test_agent.py`, `tests/test_conjunction.py`, `tests/test_propagate.py`, `tests/test_ml.py`, `tests/test_timeline_contract.py`, `tests/test_pipeline.py` · **Severity:** 🟢 LOW · **NEW in this scan**

## Root Cause

Every test file imports a large block of constants from config that are not used in any test in that file. For example `test_agent.py` imports `CPA_SIGMA_KM, DEMO_FORCED_NORADS, DRIFT_KM_PER_MPS_PER_DAY, EARTH_RADIUS_KM, MU_KM3_S2, SIM_START_UTC, SIM_END_UTC` — none of which appear in any assertion or setup in that file. This is repeated across all 5+ test files.

## Broken Code (example from test_[agent.py](http://agent.py) line 18)

```python
from config import (
    CPA_SIGMA_KM,             # ← never used
    DEMO_FORCED_NORADS,       # ← never used
    DRIFT_KM_PER_MPS_PER_DAY, # ← never used
    EARTH_RADIUS_KM,          # ← never used
    IRIDIUM_33_NORAD,         # ✓ used
    COSMOS_2251_NORAD,        # ✓ used
    MU_KM3_S2,                # ← never used
    PC_HIGH_RISK,             # ✓ used
    SIM_START_UTC,            # ← never used
    SIM_END_UTC,              # ← never used
)
```

## Fixed Code

```python
# test_agent.py — only import what is actually used:
from config import PC_HIGH_RISK, IRIDIUM_33_NORAD, COSMOS_2251_NORAD
```

## AI Prompt

> In `tests/test_agent.py`, `tests/test_conjunction.py`, `tests/test_propagate.py`, `tests/test_ml.py`, `tests/test_timeline_contract.py`, and `tests/test_pipeline.py`, each file imports a large block of constants from config (e.g., `CPA_SIGMA_KM`, `DEMO_FORCED_NORADS`, `DRIFT_KM_PER_MPS_PER_DAY`, `EARTH_RADIUS_KM`, `MU_KM3_S2`, `SIM_START_UTC`, `SIM_END_UTC`) that are never referenced in any test assertion or setup code in that file. For each test file, audit which config imports are actually used in test function bodies and assertions, then remove the unused ones. Keep only the constants that are directly referenced.
> 

---

# 🟡 NEW-BUG-46 ✨ — `web/js/render.js` globe fallback color check never triggers

**File:** `web/js/render.js` · **Lines:** 190–197 · **Severity:** 🟡 MEDIUM · **NEW in this scan**

## Root Cause

The `tileLoadProgressEvent` listener fires with `count = 0` when all pending tiles have finished loading (count = remaining tiles). The intent of the code is to detect when **no tiles loaded** (NaturalEarthII bundle missing → globe goes black). However, `viewer.scene.globe.baseColor` is already set to `#112233` at line 204 **before** the event listener even runs. So `viewer.scene.globe.baseColor.equals(Cesium.Color.BLACK)` is **always `false`** — the fallback color assignment never executes. The safety net is broken.

## Broken Code

```jsx
// web/js/render.js — lines 190-196
viewer.scene.globe.tileLoadProgressEvent.addEventListener((count) => {
  if (count === 0) {
    // This fires when ALL tiles finish loading (count = remaining tiles → 0).
    // But baseColor is already #112233 (set at line 204), never BLACK.
    if (!viewer.scene.globe.baseColor || viewer.scene.globe.baseColor.equals(Cesium.Color.BLACK)) {
      viewer.scene.globe.baseColor = Cesium.Color.fromCssColorString('#112233');  // ← NEVER REACHED
    }
  }
});

// ... later at line 203-204:
viewer.scene.backgroundColor = Cesium.Color.fromCssColorString('#0a0f1c');
viewer.scene.globe.baseColor = Cesium.Color.fromCssColorString('#112233');  // already set BEFORE event fires
```

## Fixed Code

```jsx
// Move the baseColor default BEFORE the tileLoadProgressEvent listener,
// and update the listener logic to detect actual load failures:
viewer.scene.globe.baseColor = Cesium.Color.fromCssColorString('#112233'); // set early as fallback

let tilesEverLoaded = false;
viewer.scene.globe.tileLoadProgressEvent.addEventListener((count) => {
  if (count > 0) tilesEverLoaded = true;  // tiles did start loading
  if (count === 0 && !tilesEverLoaded) {
    // Count reached 0 without any tiles ever loading → bundle likely missing
    console.warn('[render] No tiles loaded — NaturalEarthII bundle may be missing. Using baseColor fallback.');
    // baseColor is already set; globe will not appear black
  }
});
```

## AI Prompt

> In `web/js/render.js` lines 190–197, the `tileLoadProgressEvent` listener is intended to detect when NaturalEarthII tiles fail to load (globe goes black). However, `viewer.scene.globe.baseColor` is already set to `#112233` at line 204 before the event fires, so the check `baseColor.equals(Cesium.Color.BLACK)` is always `false` and the fallback assignment is never reached. Fix the listener by tracking whether any tiles were ever started (`tilesEverLoaded` boolean), and only logging a warning when `count === 0 && !tilesEverLoaded`. The baseColor fallback is already effective because it is set before any tile loading begins.
> 

---

# Summary Table

| Bug ID | File | Severity | Status | Category |
| --- | --- | --- | --- | --- |
| BUG-01 | ingest/[celestrak.py](http://celestrak.py) L91, L98 | 🔴 CRITICAL | STILL PRESENT | f-string double-brace URL |
| BUG-03 | server/**main**.py L46–60 | 🟠 HIGH | STILL PRESENT | f-string double-brace URL |
| BUG-20 | graphify-out/ committed | 🟡 MEDIUM | STILL PRESENT | Git hygiene |
| NEW-BUG-36 | sdr/[passes.py](http://passes.py) L48–62 | 🔴 CRITICAL | UNFIXED | Missing fallback constants |
| NEW-BUG-37 | conjunction/[events.py](http://events.py) L10 | 🟢 LOW | UNFIXED | Unused import |
| NEW-BUG-38 | ml/[features.py](http://features.py) L15 | 🟢 LOW | UNFIXED | Unused import |
| NEW-BUG-39 | ml/baseline_[pc.py](http://pc.py) L18 | 🟢 LOW | UNFIXED | Unused import |
| NEW-BUG-41 | [config.py](http://config.py) L8 | 🟢 LOW | UNFIXED | Dead constant |
| NEW-BUG-42 ✨ | web/js/events.js L18 | 🟢 LOW | NEW this scan | Dead JS constant |
| NEW-BUG-43 ✨ | ml/[train.py](http://train.py) L50–55 | 🟡 MEDIUM | NEW this scan | Silent data leakage |
| NEW-BUG-44 ✨ | agent/[planner.py](http://planner.py) L51–57 | 🟡 MEDIUM | NEW this scan | Silent flag ignore |
| NEW-BUG-45 ✨ | tests/ (6 files) | 🟢 LOW | NEW this scan | Mass unused imports |
| NEW-BUG-46 ✨ | web/js/render.js L190–197 | 🟡 MEDIUM | NEW this scan | Dead fallback logic |

**Total bugs:** 13 (3 still-present + 5 previously-found unfixed + **5 brand-new** ✨)