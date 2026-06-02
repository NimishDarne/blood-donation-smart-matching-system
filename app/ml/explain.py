"""SHAP-based local explanations for donor response predictions."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _feature_names(pipeline: Any) -> list[str]:
    preprocessor = pipeline.named_steps["preprocessor"]
    return list(preprocessor.get_feature_names_out())


def explain_prediction(pipeline: Any, row: pd.DataFrame) -> dict[str, Any]:
    """Return SHAP contributions, with built-in importance as a graceful fallback."""
    preprocessor = pipeline.named_steps["preprocessor"]
    classifier = pipeline.named_steps["classifier"]
    transformed = preprocessor.transform(row)
    feature_names = _feature_names(pipeline)

    try:
        import shap

        explanation = shap.TreeExplainer(classifier).shap_values(transformed)
        if isinstance(explanation, list):
            values = np.asarray(explanation[-1])[0]
        else:
            values = np.asarray(explanation)
            values = values[0, :, -1] if values.ndim == 3 else values[0]
        method = "shap"
    except Exception:
        values = np.asarray(getattr(classifier, "feature_importances_", np.zeros(len(feature_names))))
        method = "feature_importance_fallback"

    contributions = sorted(
        (
            {"feature": name, "impact": round(float(value), 4)}
            for name, value in zip(feature_names, values)
        ),
        key=lambda item: abs(item["impact"]),
        reverse=True,
    )
    return {"method": method, "top_factors": contributions[:8]}
