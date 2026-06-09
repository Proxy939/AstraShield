"""Scoring, ranking, SHAP attachment, and metrics for Phase 5.

- probability_of_collision ← Foster analytic (physics number)
- risk_score ← scaled from XGB predicted log10(Pc)  (0–1-ish, higher = riskier)
- rank ← 1-based by descending risk_score
- shap ← dict of per-feature contributions (from XGB Tree SHAP via pred_contribs)
- Metrics: Spearman (on log), AUC@PC_HIGH_RISK, precision on top-k, Iridium rank check

All numbers/config from config.py. Uses pinned xgboost + scikit-learn + scipy.
"""

from __future__ import annotations

import numpy as np
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from config import PC_HIGH_RISK, RISK_XGB_MODEL, IRIDIUM_33_NORAD, COSMOS_2251_NORAD

from .baseline_pc import foster_analytic_pc
from .features import FEAT_NAMES, extract_features
from .labels import compute_label, make_labels


def _risk_score_from_logp(logp: float | np.ndarray) -> np.ndarray:
    """Map log10(Pc) → [0,1] risk_score (higher for larger Pc / higher risk).

    Uses: np.clip((logp + 7.5) / 5.0, 0.0, 1.0)

    Internal; risk_score enables learned ranking + SHAP (probability_of_collision uses analytic Foster separately).
    """
    # Simple affine map in log space then clip
    # logp around -3.5 → ~0.87 ; -6 → lower
    rs = np.clip((logp + 7.5) / 5.0, 0.0, 1.0)
    return rs


def attach_scores(
    events: list[dict], catalog: list[dict], model: xgb.XGBRegressor | None = None
) -> list[dict]:
    """In-place update events with Pc (analytic), risk_score, rank, shap.

    Returns the events list sorted by ascending rank (1 = highest risk).
    """
    if not events:
        return events

    lookup: dict[int, dict] = {int(c["norad_id"]): c for c in catalog}
    X = np.stack([extract_features(e, lookup) for e in events])

    if model is None:
        model = load_model_for_scoring()

    y_log_pred = model.predict(X)
    pc_pred_from_model = np.power(10.0, y_log_pred)

    # probability_of_collision = analytic (Foster) for contract & Phase 6
    analytic_pc = make_labels(events, lookup)

    risk_scores = _risk_score_from_logp(y_log_pred)  # risk_score from the ML prediction (enables "learned" + SHAP)

    for i, ev in enumerate(events):
        ev["probability_of_collision"] = float(analytic_pc[i])
        ev["risk_score"] = float(risk_scores[i])

    # Ranking (stable, highest risk_score → rank 1)
    order = np.argsort([-ev["risk_score"] for ev in events])
    for rank_1based, idx in enumerate(order, start=1):
        events[idx]["rank"] = rank_1based

    # SHAP via built-in XGB (no shap package needed; matches "SHAP explainability" in stack table)
    dmat = xgb.DMatrix(X, feature_names=FEAT_NAMES)
    # shape (n_samples, n_features + 1); last col = base
    contrib_matrix = model.get_booster().predict(dmat, pred_contribs=True)
    for i, ev in enumerate(events):
        contribs = contrib_matrix[i, : len(FEAT_NAMES)]
        ev["shap"] = {name: float(contribs[k]) for k, name in enumerate(FEAT_NAMES)}

    # Return sorted by rank for convenience (timeline will store in ranked order)
    events.sort(key=lambda e: e.get("rank", 999))
    return events


def load_model_for_scoring(path: str | None = None) -> xgb.XGBRegressor:
    if path is None:
        path = RISK_XGB_MODEL
    m = xgb.XGBRegressor()
    m.load_model(path)
    return m


def compute_metrics(events: list[dict], catalog: list[dict]) -> dict:
    """Compute ranking + regression metrics. Includes Iridium-Cosmos rank check."""
    n = len(events)
    out: dict = {"n_events": n}
    if n < 2:
        out["note"] = "insufficient events for full metrics"
        return out

    lookup: dict[int, dict] = {int(c["norad_id"]): c for c in catalog}
    X = np.stack([extract_features(e, lookup) for e in events])
    y_true_pc = make_labels(events, lookup)
    y_true_log = np.log10(np.clip(y_true_pc, 1e-12, 1.0))

    model = load_model_for_scoring()
    y_pred_log = model.predict(X)

    # Spearman rank corr on the log-pc space (monotonic ranking quality)
    spear, _ = spearmanr(y_true_log, y_pred_log)
    out["spearman_log_pc"] = float(spear)

    # High-risk classification at the red-line threshold
    y_high = (y_true_pc >= PC_HIGH_RISK).astype(int)
    try:
        auc = roc_auc_score(y_high, y_pred_log)
    except ValueError:
        auc = float("nan")
    out["auc_at_pc_high_risk"] = float(auc)

    # Precision on top-5 by risk_score (proxy for precision@k)
    k = min(5, n)
    top_k_idx = np.argsort([-e["risk_score"] for e in events])[:k]
    prec_k = float(np.mean([y_high[i] for i in top_k_idx])) if k > 0 else 0.0
    out["precision_top5"] = prec_k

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

    print(f"[score] metrics: {out}")
    return out
