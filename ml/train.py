"""XGBoost training for Phase 5 (regress log10(analytic Pc) labels).

- Reproducible (fixed random_state).
- Small model suitable for thousands of events (or the tiny CI fixture).
- Saves as JSON artifact at config.RISK_XGB_MODEL (loadable by xgb without extra deps).
- Uses xgboost pinned to >=3.2,<3.3 (see requirements.txt; matches the saved model artifact).

After training, the model is used for:
  - risk_score (derived from prediction)
  - rank
  - SHAP attributions (via pred_contribs / get_booster)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

from config import RISK_XGB_MODEL

from .features import FEAT_NAMES, extract_features
from .labels import make_labels


def train_risk_model(
    events: list[dict],
    catalog: list[dict],
    random_state: int = 42,
    n_estimators: int = 60,
    max_depth: int = 4,
) -> xgb.XGBRegressor:
    """Fit XGBRegressor on log10(Pc) using the current events + catalog metadata.

    Returns the fitted model (not yet saved).
    """
    if len(events) == 0:
        raise ValueError("train_risk_model: no events to train on")

    lookup: dict[int, dict] = {int(c["norad_id"]): c for c in catalog}

    X = np.stack([extract_features(e, lookup) for e in events])
    y_pc = make_labels(events, lookup)
    # Target: log10(risk) ~ log10(Pc) clipped away from -inf
    y = np.log10(np.clip(y_pc, 1e-12, 1.0))

    if len(X) >= 5:
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.25, random_state=random_state
        )
    else:
        print("validation metrics are unreliable when training on fewer than 5 events because there is no separate hold-out set")
        X_train, X_val, y_train, y_val = X, X, y, y

    model = xgb.XGBRegressor(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=0.08,
        subsample=0.85,
        colsample_bytree=0.9,
        random_state=random_state,
        objective="reg:squarederror",
        tree_method="hist",  # reproducible + fast
    )

    model.fit(
        X_train,
        y_train,
        eval_set=[(X_val, y_val)],
        verbose=False,
    )

    preds = model.predict(X_val)
    mse = mean_squared_error(y_val, preds)
    print(f"[train] XGBRegressor on {len(X)} events | val_mse(log10Pc)={mse:.5f} | features={FEAT_NAMES}")
    return model


def save_model(model: xgb.XGBRegressor, path: str | None = None) -> str:
    """Persist model as JSON (the committed artifact)."""
    if path is None:
        path = RISK_XGB_MODEL
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    model.save_model(str(p))
    print(f"[train] saved model artifact -> {p}")
    return str(p)


def load_model(path: str | None = None) -> xgb.XGBRegressor:
    """Load a previously saved JSON model."""
    if path is None:
        path = RISK_XGB_MODEL
    model = xgb.XGBRegressor()
    model.load_model(str(path))
    return model
