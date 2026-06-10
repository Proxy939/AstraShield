# AstraShield — Deep Code Audit (v2, line-by-line, every file)

This is a second, deeper pass that reads **every** source file in the repo and adds new findings on top of the first audit. Dynamic checks run this pass:

- `python -m py_compile` over **every** `.py` → **ALL COMPILE OK** (no syntax/import-time errors).
- `node --check` over **every** `web/js/*.js` → only **`catalog.js` fails** (confirmed below).
- Runtime reproduction of the CelesTrak URL bug and the altitude-band filter (both confirmed broken).

---

## A. Confirmed critical bugs (carried from v1, re-verified)

### A1. `web/js/catalog.js:87` — extra `}` → whole UI dead
`node --check` still fails: `catalog.js:90 ... SyntaxError: Unexpected token 'function'`. `loadCatalog()` is closed twice; `Astra.catalog` never defines → globe never loads. **One-char fix:** delete the stray brace at line 87.

### A2. `ingest/celestrak.py:91,98` — malformed download URLs
f-string doubled braces produce `{https://celestrak.org/...?GROUP=active}&FORMAT=tle` (literal braces, `&FORMAT=tle` outside). Live TLE fetch always fails (offline cache hides it). Remove the doubled braces.

---

## B. NEW deeper findings (this pass)

### 🟠 B1. Altitude-band filter EXCLUDES the Iridium/Cosmos debris clouds it claims to include — `ingest/celestrak.py:163-179`
```python
band_low  = 400.0 - ALTITUDE_FILTER_KM   # = 350
band_high = 650.0 + ALTITUDE_FILTER_KM   # = 700   ← comment says "generous to include Iridium ~780"
...
overlaps = (ra >= band_low and rp <= band_high)
```
Iridium-33, Cosmos-2251, and their debris clouds orbit at **~780 km**. For a ~780 km object `rp ≈ 780 > 700`, so `rp <= band_high` is **False** → the object is dropped. Runtime check confirms: `band=[350,700] km, iridium overlaps? False`.

**Consequences:**
- The groups `iridium-33-debris`, `cosmos-2251-debris`, `iridium-NEXT` (the hundreds of objects central to the 2009 demo narrative) are fetched but then **filtered out**.
- The primary pair (24946 / 22675) only survives because it's in `FORCED_NORADS`, not because the filter works.
- The comment on line 164 directly contradicts the math.

**Fix:** raise `band_high` to ~850 km (or better, keep an object if its `[rp, ra]` range intersects `[band_low, band_high]` using the correct congestion band that actually spans 780 km).

### 🟡 B2. ML model can't "see" 2 of its 3 features → SHAP "why" panel is noise — `ml/score.py`, `ml/baseline_pc.py`, `ml/labels.py`
The XGB regressor is trained to predict the **Foster analytic Pc**, but `foster_analytic_pc()` depends only on `miss_distance` and the **type-based sigma** — it ignores `rel_velocity_km_s` (explicitly: "accepted ... but not used") and never receives `object_size`. Yet `FEAT_NAMES = [miss_distance_km, rel_velocity_km_s, object_size]`.

Result: the target has **zero dependence** on two of the three features, so:
- `risk_score` collapses to a monotonic function of miss distance.
- The per-event `shap` contributions for `rel_velocity_km_s` and `object_size` (shown in the Phase 8 "why" UI) are essentially **noise around zero** — the explainability is misleading.

**Fix:** make the label actually depend on rel-velocity/size (e.g. velocity-scaled encounter or size-based hard-body radius), or drop those features from `FEAT_NAMES` so the contract matches reality.

### 🟡 B3. CPA acceptance window drops the backward half-step — `conjunction/refine.py:50,59` (re-confirmed with full file)
```python
if 0.0 <= t_star <= dt and d < max_miss:   # rejects negative t_star
```
Broadphase flags a candidate **at** sample `t`; the true CPA between `t-1` and `t` gives a **negative** `t_star` and is rejected. The docstring even admits `t_star` "may be outside [0,dt]". Combined with `conjunction/__main__.py:99-107` (which only refines at the candidate's own `t`), real closest approaches are missed or recorded one step late with an inflated miss distance. **Fix:** center the window (`-dt <= t_star <= dt`) or refine from `t-1` with `[0, 2·dt]`.

### 🟢 B4. `ml/score.py:56` — dead computation
`pc_pred_from_model = np.power(10.0, y_log_pred)` is computed and never used. Harmless but confusing; remove it.

### 🟢 B5. `ml/score.py:67-68` — ranking is not stable despite the comment
Comment says “Ranking (stable, highest risk_score → rank 1)” but the code uses `np.argsort([-risk...])` with the **default quicksort**, so tied `risk_score`s get arbitrary order. Pass `kind="stable"` for reproducible ranks (matters for CI determinism).

### 🟢 B6. `web/js/render.js:374` — orbit-period fallback has wrong units
```js
const mm = satrec.no || (2 * Math.PI / (90 * 60)); // fallback ~90min
```
`satrec.no` is **radians/minute**, but the fallback `2π/(90*60)` is **radians/second**. If `satrec.no` is ever falsy, `periodMin = 2π/mm` becomes ~5400 “minutes” instead of 90 → grossly wrong orbit sampling. Use `2*Math.PI/90`. (Low: `satrec.no` is normally present.)

### 🟢 B7. `ingest/celestrak.py:56-65` — `_classify_object_type` never returns `UNKNOWN`
The default branch returns `"PAYLOAD"`, so a genuinely unclassified object is treated as a payload and gets the **smallest** sigma (0.180 km), which **inflates** its Pc. The `"UNKNOWN"` sigma entry in `TYPE_SIGMA_KM` is effectively dead. **Fix:** return `"UNKNOWN"` when no pattern matches.

### 🟢 B8. `scripts/create_screens.py` — sidebar nav labels are shifted vs page titles
`PHASES` titles say phase_6 = “Conjunction (Agentic Planner)” and phase_7 = “Avoidance (Backend Server)”, but the generated sidebar `links` label phase_6 = **“Avoidance”** and phase_7 = **“Monitoring”**. The nav names don’t match the destination page titles → confusing navigation. Align the labels.

### 🟢 B9. `web/js/render.js:64` — brittle environment detection
Worker bundle path is chosen by `location.pathname.includes('/frontend of astrashield/')` (a literal, space-containing folder name) and `'/phase_8_3d_'`. Any directory rename silently breaks satellite.js loading in the worker (→ zero propagated points). Prefer a single absolute/served asset path or a `<script data-...>` config value.

### 🟢 B10. `agent/maneuver.py:84` + duplicated selector — dead code & duplication
- Line 84 computes `rescreened = rescreen(...)` and never uses it (the value from `simulate_maneuver` is used instead).
- The maneuver-object heuristic is duplicated in `agent/tools.py::_select_maneuver_object` and `agent/maneuver.py::choose_maneuver_object_id`; they can drift out of sync. Consolidate to one.

### 🟢 B11. `propagate/propagate.py:128-143` — ISS sanity compares against the sim epoch, not the TLE epoch
`validate_iss_sanity` checks altitude/speed at the **first sim step** (`SIM_START_UTC = 2026-06-12`). If the catalog TLE epoch is far from that date, SGP4 extrapolation drift can trip the 380–450 km / 7.5–7.8 km/s warnings even for a healthy TLE. It’s a soft warning, but it can produce misleading “WARNING” output. Consider validating at the TLE epoch.

---

## C. Items re-confirmed from v1 (still open)

- **Demo result is injected, not computed** (`astrashield/pipeline.py::_ensure_golden_iridium_cosmos_event`): the golden `evt-0001` is hard-coded and force-ranked #1; with the shipped fixture the real pipeline yields **0 events**. Tied to B1 above (no debris → no real conjunctions).
- **Verify gate checks only ordering, not values** (`scripts/verify_timeline.py`, `pipeline.verify`).
- **Self-scoring tests** that cannot fail (`tests/test_pipeline.py` uses a synthetic list + `assert >= 0`).
- **`ml/train.py:50-56`** trains and validates on the **same** data when `<5` events.
- **`server/__main__.py`** banner prints literal-brace URLs.
- **`conjunction/broadphase.py`** rebuilds a cKDTree every timestep (perf hot spot).
- **`web/js/main.js:` / `catalog.js`** `../../data/golden/timeline.json` relative fallback path doesn’t resolve from served roots.
- **`server/app.py`** dev `SECRET_KEY` fallback + open `/<path:path>` static catch-all (with `cors_allowed_origins="*"`).
- **`server/api.py`** maneuver shim omits `maneuver_object_id`.
- **`sdr/passes.py`** elevation uses geocentric “up” + approximate GMST.

---

## D. Confirmed-clean (deep read, no action needed)

- **All Python compiles**; all imports resolve under both `python -m pkg` and direct execution (consistent try/except sys.path pattern).
- **`agent/` module** is genuinely deterministic; the recent fixes (`startswith("Rule-based fallback:")` sentinel, explicit `IRIDIUM_33_NORAD` fallback constant) are correct.
- **`conjunction/events.py`, `validate.py`** schema/time-mapping logic is sound (modulo the refine window in B3).
- **`propagate/propagate.py`** vectorized SatrecArray + Vallado spot-checks are correct; only the float32 cache + ISS-epoch caveat (B11) apply.
- **`tests/test_conjunction.py`, `test_ml.py`, `test_propagate.py`, `test_agent.py`** exercise real phase functions on synthetic/fixture data (good), though they require network deps (sgp4/xgboost) to run.
- **`web/js/render.js`** worker reqId map + `loadCatalog` satrec caching is a sound design (the only issues are B6/B9).
- **`scripts/download_assets.py`** correctly fetches satellite.js + Cesium for offline use.

---

## E. Priority order (updated)

1. `catalog.js` brace (A1) — unblocks the entire UI.
2. CelesTrak URLs (A2) + **altitude band (B1)** — together they’re why no real catalog/debris/events exist offline.
3. Refine CPA window (B3) — conjunction correctness.
4. De-fake the demo (pipeline injection / verify gate / self-scoring tests) so the Iridium-Cosmos result emerges from real data once B1 is fixed.
5. ML feature/label coherence (B2) + stable ranking (B5) + dead code (B4, B10).
6. Remaining low-severity polish (B6–B11 and the v1 carryovers in section C).
