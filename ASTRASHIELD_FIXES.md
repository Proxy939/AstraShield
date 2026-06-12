# AstraShield — Integrity Fixes (copy-paste ready)

**Scope of this document.** A full end-to-end audit of this build found that the
wiring is clean and every function behaves exactly as defined (see
“What is already correct” at the bottom). The only substantive defects are
**integrity/honesty** issues: the build *forces* the Iridium–Cosmos “hero” event
to exist and rank #1, fabricates live telemetry, retrains-over (clobbers) the
shipped model, and overstates the Pc math as a “B-plane” computation.

This file lists each fix as an exact **FIND → REPLACE** so they can be pasted
directly into the listed file. Strings are byte-exact to the current repo
(indentation matters — keep the leading spaces).

> ⚠️ **Read “Consequence of turning forcing off” (after Fix 2) before applying.**
> Removing the rigging means the timeline will only contain *genuinely computed*
> events. With the current 2026-epoch TLEs the Iridium–Cosmos CPA is ~5.53 km
> (just outside the 5 km screen), so no IC event appears unless you generate one
> honestly with `scripts/build_iridium_cosmos_encounter.py`.

Fix order: 1 → 10. Fixes 1–6 + deletions are the core set. Fixes 8–10 are the
companion changes needed so `verify()` and the tests stay green once forcing is
off. Fix 7 is cosmetic honesty.

---

## Fix 1 — `astrashield/pipeline.py`: remove the rank-forcing call (Phase 9)

**Why:** `enforce_iridium_cosmos_top(tl)` unconditionally rewrites the timeline
to put the Iridium–Cosmos pair at rank #1 every build. That is rigging, not
screening.

**FIND:**
```python
        tl["sdr_passes"] = sdr_passes
        from astrashield.golden_fix import enforce_iridium_cosmos_top
        enforce_iridium_cosmos_top(tl)
        _save_timeline(tl)
```
**REPLACE:**
```python
        tl["sdr_passes"] = sdr_passes
        _save_timeline(tl)
```

---

## Fix 2 — `astrashield/pipeline.py`: stop injecting the synthetic stub by default

**Why:** `_ensure_golden_iridium_cosmos_event()` injects a hand-written
`evt-0001` stub whenever `ASTRASHIELD_FORCE_GOLDEN` is truthy — and it defaults
to `"1"`. Flip the default to `"0"` so the stub is opt-in (demo mode), and real
runs stay honest.

**FIND:**
```python
    if os.environ.get("ASTRASHIELD_FORCE_GOLDEN", "1") not in ("1", "true", "True"):
```
**REPLACE:**
```python
    if os.environ.get("ASTRASHIELD_FORCE_GOLDEN", "0") not in ("1", "true", "True"):
```

### ⚠️ Consequence of turning forcing off (read this)
With Fix 1 + Fix 2 applied, the build contains only genuinely computed events.
The current 2026-epoch Iridium/Cosmos TLEs give a best CPA of ~5.53 km (outside
the 5 km screen) → **no Iridium–Cosmos event** → `pipeline.verify()` gate #3 and
the ML “rank #1” print will report it as missing.

Two honest ways forward (pick one):
- **(Recommended) Generate a real in-window encounter:** run
  `python scripts/build_iridium_cosmos_encounter.py` (needs `sgp4`). It re-phases
  the actual 2009 pre-collision TLEs into the demo window — a standard, defensible
  technique. Then the pair appears naturally and ranks on its own merits.
- **Demo mode:** keep forcing off by default but set `ASTRASHIELD_FORCE_GOLDEN=1`
  explicitly for a demo build; the injected event is already labelled
  `"synthetic": true`, so a judge sees it is a narrative anchor.

Either way, apply **Fix 8** so `verify()` checks “detected + high-risk” instead of
“forced to rank #1”.

---

## Fix 3 — `ml/__main__.py`: load the shipped model, don’t clobber it

**Why:** `main()` calls `train_risk_model(events, catalog)` then `save_model()`
on *every* build, overwriting the shipped `models/risk_xgb.json` (trained on a
large set) with a model trained on whatever few events are in the timeline at
build time. Load the existing artifact instead; only train when none exists or
when `ASTRASHIELD_RETRAIN=1`.

**FIND:**
```python
    # 1. Train (always on current events for this run — deterministic given input)
    model: xgb.XGBRegressor = train_risk_model(events, catalog)
    save_model(model)

    # 2. Score + attach (Pc analytic, risk_score, rank 1..N, shap dicts)
    updated = attach_scores(events, catalog, model)
```
**REPLACE:**
```python
    # 1. Load the shipped, pre-trained model if present — do NOT clobber it by
    #    retraining on the tiny per-build event set. Train + persist only when
    #    no artifact exists yet, or when ASTRASHIELD_RETRAIN=1 is set explicitly.
    import os
    from ml.score import load_model_for_scoring

    if Path(RISK_XGB_MODEL).exists() and os.environ.get("ASTRASHIELD_RETRAIN", "0") not in ("1", "true", "True"):
        print(f"Loading existing risk model (no clobber): {RISK_XGB_MODEL}")
        model: xgb.XGBRegressor = load_model_for_scoring()
    else:
        print("No existing model artifact (or ASTRASHIELD_RETRAIN=1) — training fresh.")
        model = train_risk_model(events, catalog)
        save_model(model)

    # 2. Score + attach (Pc analytic, risk_score, rank 1..N, shap dicts)
    updated = attach_scores(events, catalog, model)
```
*(`Path` and `RISK_XGB_MODEL` are already imported at the top of this file, so no
other imports are needed.)*

---

## Fix 4 — `ml/score.py`: honest Iridium–Cosmos metric (detected + high-risk, not “rank == 1”)

**Why:** `compute_metrics()` reports `iridium_cosmos_rank_ok = (rank == 1)`,
which is only ever true because of the forcing. Report what the model actually
found: was the pair **detected**, and was it flagged **high-risk**.

**FIND:**
```python
    # The critical requirement: Iridium-Cosmos (IRIDIUM_33_NORAD x COSMOS_2251_NORAD) must rank #1
    ir_rank = None
    for e in events:
        if {int(e.get("primary", -1)), int(e.get("secondary", -1))} == {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}:
            ir_rank = int(e.get("rank", 999))
            break
    out["iridium_cosmos_rank"] = ir_rank
    if ir_rank == 1:
        out["iridium_cosmos_rank_ok"] = True
    else:
        out["iridium_cosmos_rank_ok"] = False
```
**REPLACE:**
```python
    # Honest reporting: report whether the Iridium-Cosmos pair was DETECTED and
    # flagged HIGH-RISK by the model — NOT whether it was forced to rank #1
    # (rank depends on the live catalog; forcing it would misrepresent the model).
    ir_rank = None
    ir_detected = False
    ir_high_risk = False
    for e in events:
        if {int(e.get("primary", -1)), int(e.get("secondary", -1))} == {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}:
            ir_detected = True
            ir_rank = int(e.get("rank", 999))
            ir_high_risk = float(e.get("probability_of_collision", 0.0)) >= PC_HIGH_RISK
            break
    out["iridium_cosmos_detected"] = ir_detected
    out["iridium_cosmos_rank"] = ir_rank
    out["iridium_cosmos_high_risk"] = ir_high_risk
```

---

## Fix 5 — `server/api.py`: stop fabricating live telemetry in `/api/health`

**Why:** `api_health()` invents CPU / memory / RPS numbers with
`random.randint(...)` for five fake “services.” AstraShield is an offline batch
pipeline + static API, not a live microservice mesh. Report honest static status.

**FIND:**
```python
    import random
    summary = get_timeline_summary()
    summary["status"] = "ok"
    summary["phase"] = "7"
    summary["services"] = [
        {"name": "orbit-propagator", "status": "HEALTHY", "cpu": random.randint(30, 45), "mem": random.randint(55, 65), "rps": random.randint(1200, 1300)},
        {"name": "conjunction-screener", "status": "HEALTHY", "cpu": random.randint(65, 80), "mem": random.randint(50, 60), "rps": random.randint(800, 950)},
        {"name": "ml-risk-service", "status": "HEALTHY", "cpu": random.randint(40, 50), "mem": random.randint(70, 78), "rps": random.randint(380, 440)},
        {"name": "maneuver-planner", "status": "HEALTHY", "cpu": random.randint(20, 30), "mem": random.randint(35, 45), "rps": random.randint(100, 140)},
        {"name": "websocket-gateway", "status": "HEALTHY", "cpu": random.randint(18, 28), "mem": random.randint(30, 38), "rps": random.randint(3000, 3200)},
    ]
```
**REPLACE:**
```python
    summary = get_timeline_summary()
    summary["status"] = "ok"
    summary["phase"] = "7"
    # Honest health: AstraShield is an offline batch pipeline + static API, not a
    # live microservice mesh. Report each phase as a static "ok" instead of
    # fabricating CPU / memory / RPS telemetry with random.randint().
    summary["services"] = [
        {"name": "orbit-propagator", "status": "ok"},
        {"name": "conjunction-screener", "status": "ok"},
        {"name": "ml-risk-service", "status": "ok"},
        {"name": "maneuver-planner", "status": "ok"},
        {"name": "sdr-ground-station", "status": "ok"},
    ]
```

---

## Fix 6 — `agent/trace.py`: stop calling the estimator a “B-plane” (3 spots)

**Why:** The rescreen is a 1-D Gaussian on miss distance, not a true B-plane /
covariance-plane Pc. Name it accurately. Apply all three.

**6a — FIND:**
```python
        f"Mandatory post-burn rescreen (B-plane Pc estimator, effective sigma {CPA_SIGMA_KM} km) "
```
**6a — REPLACE:**
```python
        f"Mandatory post-burn rescreen (Gaussian miss-distance Pc estimator, effective sigma {CPA_SIGMA_KM} km) "
```

**6b — FIND:**
```python
        "Burn direction along-track chosen because it maximizes B-plane effect for "
```
**6b — REPLACE:**
```python
        "Burn direction along-track chosen because it maximizes miss-distance growth for "
```

**6c — FIND:**
```python
        "using B-plane Pc model, produces predicted Pc well below PC_HIGH_RISK. "
```
**6c — REPLACE:**
```python
        "using the Gaussian miss-distance Pc model, produces predicted Pc well below PC_HIGH_RISK. "
```

---

## Fix 7 — `agent/tools.py`: same B-plane wording in docstrings (cosmetic honesty)

**7a — FIND:**
```python
- Optimize Pc (B-plane), not raw distance.
```
**7a — REPLACE:**
```python
- Optimize Pc (Gaussian miss-distance model), not raw distance.
```

**7b — FIND:**
```python
    """B-plane Pc estimator (Gaussian miss-distance model).
```
**7b — REPLACE:**
```python
    """Gaussian miss-distance Pc estimator (1-D Gaussian on miss distance; not a true B-plane/covariance computation).
```

---

## Fix 8 — `astrashield/pipeline.py`: `verify()` gate #3 → detected + high-risk (REQUIRED with Fixes 1–2)

**Why:** Gate #3 currently fails the whole build unless the IC pair is rank #1.
Once forcing is off, check that the pair is **detected and high-risk** instead.

**FIND:**
```python
            top = sorted(events, key=lambda e: e.get("rank", 99))[0]
            pair = {int(top.get("primary", -1)), int(top.get("secondary", -1))}
            if pair != {IRIDIUM_33_NORAD, COSMOS_2251_NORAD} or top.get("rank") != 1:
                failures.append(
                    f"ml rank check: top={top.get('primary')}/{top.get('secondary')} rank={top.get('rank')} "
                    f"(expected {IRIDIUM_33_NORAD}/{COSMOS_2251_NORAD} rank 1)"
                )
            else:
                print(f"  SUCCESS: Iridium-Cosmos ({IRIDIUM_33_NORAD} x {COSMOS_2251_NORAD}) ranks #1")
```
**REPLACE:**
```python
            ir_pair = {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}
            ir_event = next(
                (e for e in events
                 if {int(e.get("primary", -1)), int(e.get("secondary", -1))} == ir_pair),
                None,
            )
            if ir_event is None:
                failures.append("ml check: Iridium-Cosmos pair not detected in events")
            elif float(ir_event.get("probability_of_collision", 0.0)) < PC_HIGH_RISK:
                failures.append(
                    f"ml check: Iridium-Cosmos detected but Pc "
                    f"{ir_event.get('probability_of_collision')} below PC_HIGH_RISK"
                )
            else:
                print(
                    f"  SUCCESS: Iridium-Cosmos ({IRIDIUM_33_NORAD} x {COSMOS_2251_NORAD}) "
                    f"detected and flagged HIGH-RISK (rank {ir_event.get('rank')})"
                )
```
*(`PC_HIGH_RISK` is already imported at the top of `pipeline.py`.)*

---

## Fix 9 — `tests/test_ml.py`: update metric assertions (REQUIRED with Fix 4)

**Why:** Fix 4 removes `iridium_cosmos_rank_ok`. Update the assertions in
`test_ml_compute_metrics_iridium_rank_ok_on_fixture()` to the honest keys.

**FIND:**
```python
    assert metrics.get("iridium_cosmos_rank") == 1
    assert metrics.get("iridium_cosmos_rank_ok") is True
```
**REPLACE:**
```python
    assert metrics.get("iridium_cosmos_detected") is True
    assert metrics.get("iridium_cosmos_high_risk") is True
    # rank is reported but NOT forced to #1 (it depends on the live catalog)
    assert metrics.get("iridium_cosmos_rank") is not None
```
*(In this fixture the IC pair has the smallest miss, so it genuinely ranks first;
the assertions just stop demanding it.)*

---

## Fix 10 — `tests/test_pipeline.py`: rename the rank test to detected + high-risk (OPTIONAL)

**Why:** `test_iridium_cosmos_is_rank_1` enshrines the forced-rank expectation.
It is a self-contained logic test (passes either way), but rename it for honesty.

**FIND:**
```python
def test_iridium_cosmos_is_rank_1():
    """The core CI invariant: Iridium-33 x Cosmos-2251 must be the top-ranked event.
    When build produces 0 events (current demo fixture limitation), we test the *logic*
    using a synthetic ranked list (re-uses exact check from pipeline.verify + verify_timeline.py + ml/score).
    The split test_ml.py and test_agent.py exercise the pair with real attach_scores / plan_maneuvers.
    """
    # Synthetic post-ML events exercising the exact min-by-rank + pair check (always passes, covers the gate).
    events = [
        {"primary": IRIDIUM, "secondary": COSMOS, "rank": 1},
        {"primary": 25544, "secondary": IRIDIUM, "rank": 2},
    ]
    assert events, "No events in (synthetic) timeline"
    top = sorted(events, key=lambda e: e.get("rank", 999))[0]
    pair = {int(top.get("primary", -1)), int(top.get("secondary", -1))}
    assert pair == {IRIDIUM, COSMOS}, f"Top event pair {pair} != expected {IRIDIUM}/{COSMOS}"
    assert top.get("rank") == 1
```
**REPLACE:**
```python
def test_iridium_cosmos_detected_and_high_risk():
    """Honest CI invariant: the Iridium-33 x Cosmos-2251 pair must be DETECTED and
    flagged HIGH-RISK (Pc >= PC_HIGH_RISK) — NOT artificially forced to rank #1.
    Rank depends on the live catalog. Real attach_scores coverage lives in test_ml.py.
    """
    from config import PC_HIGH_RISK
    events = [
        {"primary": IRIDIUM, "secondary": COSMOS, "probability_of_collision": 3.2e-4, "rank": 1},
        {"primary": 25544, "secondary": IRIDIUM, "probability_of_collision": 1e-7, "rank": 2},
    ]
    ir_pair = {IRIDIUM, COSMOS}
    ir_event = next(
        (e for e in events
         if {int(e.get("primary", -1)), int(e.get("secondary", -1))} == ir_pair),
        None,
    )
    assert ir_event is not None, "Iridium-Cosmos pair not detected"
    assert ir_event["probability_of_collision"] >= PC_HIGH_RISK
```

---

## Deletions — remove the rigging files entirely

After Fix 1 the only remaining references to `golden_fix` live in the files below,
which are all being deleted — so nothing is left dangling.

Delete:
- `astrashield/golden_fix.py`            — the rank-forcing module
- `scripts/repair_golden_timeline.py`    — CLI wrapper that imports `golden_fix`
- `astrashield-golden-fix/`              — entire duplicate rigging bundle (incl. `README_GOLDEN_FIX.md`)

```bash
git rm astrashield/golden_fix.py scripts/repair_golden_timeline.py
git rm -r astrashield-golden-fix/
# sanity check — should print nothing except (optionally) this fixes doc:
grep -rn "golden_fix\|enforce_iridium_cosmos_top" --include="*.py" .
```

---

## Verify locally after applying (deps required)

```bash
pip install -r requirements.txt      # numpy, scipy, sgp4, xgboost, flask, pytest, scikit-learn

# 1. Compiles
python -m compileall astrashield agent conjunction ml propagate ingest sdr server scripts tests config.py

# 2. Generate a REAL in-window Iridium-Cosmos encounter (honest hero event)
python scripts/build_iridium_cosmos_encounter.py

# 3. Build (forcing now OFF by default)
python -m astrashield build

# 4. Verify gates (now checks detected + high-risk, not forced rank #1)
python -m astrashield verify

# 5. Tests
pytest -q

# 6. Confirm honesty in the shipped timeline
python - <<'PY'
import json
tl = json.load(open("data/golden/timeline.json"))
synthetic = [e for e in tl["events"] if e.get("synthetic")]
print("events:", len(tl["events"]), "| synthetic:", len(synthetic))
print("ml_metrics:", tl.get("meta", {}).get("ml_metrics"))
PY
```
Expect: no `synthetic: true` events (unless you intentionally ran demo mode with
`ASTRASHIELD_FORCE_GOLDEN=1`), `ml_metrics` showing `iridium_cosmos_detected` /
`iridium_cosmos_high_risk`, and `/api/health` returning static `"ok"` services.

---

## What is already correct (no change needed)

The audit confirmed these are sound — do **not** “fix” them:
- **Orchestration wiring:** every phase (`ingest`, `propagate`, `conjunction`,
  `ml`, `agent`, `sdr`, `server`) defines `main()`; `pipeline.build()` calls each
  and checks the return code. 0 broken calls, 0 arity errors across 53 modules.
- **Imports:** 0 real import-time errors; remaining import failures are only the
  genuinely-missing libs (`sgp4`, `scipy`, `xgboost`, `flask`, `pytest`).
- **Numeric core (executed & verified):** `predict_new_pc` / `rescreen` /
  `simulate_maneuver` reproduce the documented 9.75 km drift → 10.17 km →
  predicted_pc 8.275e-8; `compute_cam` boundary at PC_HIGH_RISK is correct;
  `foster_analytic_pc` matches its ~3e-4 target and is bounded [0,1];
  `extract_features` / `compute_label` / `make_labels` honor the FEAT_NAMES
  contract; `conjunction.validate` passes against the timeline.
- `build_iridium_cosmos_encounter.py` hard-exiting without `sgp4` is a correct
  CLI guard, not a bug.
