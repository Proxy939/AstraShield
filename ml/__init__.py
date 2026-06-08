"""ml — Phase 5 (ML Risk Ranking) package.

Modules:
- baseline_pc.py: Foster 2D analytic Pc (labels)
- features.py: miss / rel_v / object_size extraction + names
- labels.py: label computation wrapper
- train.py: XGBRegressor (log10(Pc)) + save/load
- score.py: attach risk_score/rank/shap + metrics (Spearman/AUC/precision, Iridium check)
- __main__.py: orchestrator (updates timeline events + produces models/risk_xgb.json)
"""

__all__ = ["baseline_pc", "features", "labels", "train", "score"]
