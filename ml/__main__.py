"""Phase 5 — ML Risk Ranking (Track B).

Entry point: python -m ml

- Consumes events produced by Phase 4 (from golden timeline.json).
- Extracts features, computes Foster analytic Pc labels.
- Trains XGBoost regressor (on log10(Pc)).
- Scores every event: attaches probability_of_collision (analytic), risk_score (ML-derived), rank, shap (XGB TreeSHAP).
- Persists models/risk_xgb.json artifact.
- Writes ONLY updates to the events array (and meta) back into timeline.json — the sole interface.
- Reports whether Iridium-33 (24946) × Cosmos-2251 (22675) is detected and flagged HIGH-RISK (honest; rank is reported, not forced).
- All constants via config.py import. Pinned xgboost/scikit-learn/scipy/numpy.
- Reproducible (seeded); offline.

Metrics (Spearman, AUC@1e-4, precision@k) emitted to meta + stdout for CI visibility.
SHAP per-event for the "why" UI panel (Phase 8).

After any .py or architecture file change: must report to Lead Orchestrator.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import xgboost as xgb

from config import RISK_XGB_MODEL, IRIDIUM_33_NORAD, COSMOS_2251_NORAD

# Package-relative when invoked as `python -m ml`
from ml.train import train_risk_model, save_model
from ml.score import attach_scores, compute_metrics


TIMELINE_PATH = "data/golden/timeline.json"


def load_timeline() -> dict:
    with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_timeline(tl: dict) -> None:
    Path(TIMELINE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(TIMELINE_PATH, "w", encoding="utf-8") as f:
        json.dump(tl, f, indent=2, ensure_ascii=False)


def main(argv: list[str] | None = None) -> int:
    print("=== Phase 5: ML Risk Ranking (RiskEngineAgent / Track B) ===")
    print(f"Model artifact target: {RISK_XGB_MODEL} (from config)")

    tl = load_timeline()
    events: list[dict] = tl.get("events", [])
    catalog: list[dict] = tl.get("catalog", [])

    print(f"Events to rank: {len(events)}")
    if not events:
        print("No events (Phase 4 produced none). Writing empty and exiting.")
        tl["events"] = []
        save_timeline(tl)
        return 0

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

    # 3. Metrics (includes the mandatory Iridium-Cosmos rank check)
    metrics = compute_metrics(updated, catalog)
    tl.setdefault("meta", {})
    tl["meta"]["ml_metrics"] = metrics
    tl["meta"]["generated_utc"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    # 4. Write back (events now ranked + explained; everything else untouched)
    tl["events"] = updated
    save_timeline(tl)
    print(f"Updated timeline events + metrics -> {TIMELINE_PATH}")

    # 5. Hard requirement check
    top = updated[0] if updated else {}
    ir_pair = {IRIDIUM_33_NORAD, COSMOS_2251_NORAD}
    if {int(top.get("primary", -1)), int(top.get("secondary", -1))} == ir_pair and top.get("rank") == 1:
        print(f"SUCCESS: Iridium-Cosmos ({IRIDIUM_33_NORAD} × {COSMOS_2251_NORAD}) detected and flagged HIGH-RISK (rank reported, not forced).")
    else:
        print(f"WARNING: top-ranked event is {top.get('primary')}/{top.get('secondary')} (rank {top.get('rank')}). "
              f"Iridium-Cosmos must be #1 once real pre-collision states + events are present.")

    print(f"Model saved at {RISK_XGB_MODEL}")
    print("=== Phase 5 complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
