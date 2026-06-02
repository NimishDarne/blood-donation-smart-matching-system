"""Train and compare donor response-prediction models."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from app.models.domain import BLOOD_GROUPS
from app.utils.config import DATA_DIR, METRICS_PATH, MODEL_PATH, ensure_runtime_directories

logger = logging.getLogger(__name__)

FEATURES = [
    "age",
    "blood_group",
    "distance",
    "previous_donations",
    "availability",
    "days_since_last_donation",
]
NUMERIC_FEATURES = [
    "age",
    "distance",
    "previous_donations",
    "availability",
    "days_since_last_donation",
]
CATEGORICAL_FEATURES = ["blood_group"]
TARGET = "responded"


def generate_training_data(rows: int = 1200, seed: int = 42) -> pd.DataFrame:
    """Generate a reproducible educational dataset with realistic response tendencies."""
    rng = np.random.default_rng(seed)
    age = rng.integers(18, 66, rows)
    blood_group = rng.choice(BLOOD_GROUPS, rows)
    distance = np.round(rng.gamma(shape=2.1, scale=9.0, size=rows), 2)
    previous_donations = rng.poisson(2.2, rows)
    availability = rng.binomial(1, 0.72, rows)
    days_since_last_donation = rng.integers(1, 730, rows)

    logit = (
        2.1 * availability
        - 0.055 * distance
        + 0.20 * np.minimum(previous_donations, 6)
        + 0.002 * np.minimum(days_since_last_donation, 365)
        - 0.02 * np.abs(age - 36)
        - 1.1
    )
    probability = 1 / (1 + np.exp(-logit))
    responded = rng.binomial(1, probability)
    return pd.DataFrame(
        {
            "age": age,
            "blood_group": blood_group,
            "distance": distance,
            "previous_donations": previous_donations,
            "availability": availability,
            "days_since_last_donation": days_since_last_donation,
            TARGET: responded,
        }
    )


def _preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        [
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            ("blood_group", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
        ]
    )


def _models(seed: int) -> dict[str, Any]:
    models: dict[str, Any] = {
        "random_forest": RandomForestClassifier(
            n_estimators=220,
            max_depth=8,
            min_samples_leaf=3,
            class_weight="balanced",
            random_state=seed,
        )
    }
    try:
        from xgboost import XGBClassifier

        models["xgboost"] = XGBClassifier(
            n_estimators=180,
            max_depth=4,
            learning_rate=0.06,
            subsample=0.9,
            colsample_bytree=0.9,
            eval_metric="logloss",
            random_state=seed,
        )
    except ImportError:
        logger.warning("xgboost is unavailable; training Random Forest only")
    return models


def _evaluate(y_true: pd.Series, y_predicted: np.ndarray) -> dict[str, float]:
    return {
        "accuracy": round(accuracy_score(y_true, y_predicted), 4),
        "precision": round(precision_score(y_true, y_predicted, zero_division=0), 4),
        "recall": round(recall_score(y_true, y_predicted, zero_division=0), 4),
        "f1_score": round(f1_score(y_true, y_predicted, zero_division=0), 4),
    }


def train_and_save(
    dataset_path: Path | str | None = None,
    model_path: Path | str = MODEL_PATH,
    seed: int = 42,
) -> dict[str, Any]:
    """Train candidates, choose the highest F1 model, and save an inference bundle."""
    ensure_runtime_directories()
    dataset_path = Path(dataset_path or DATA_DIR / "response_training.csv")
    if dataset_path.exists():
        data = pd.read_csv(dataset_path)
    else:
        data = generate_training_data(seed=seed)
        data.to_csv(dataset_path, index=False)

    missing_columns = sorted(set(FEATURES + [TARGET]) - set(data.columns))
    if missing_columns:
        raise ValueError(f"Training dataset is missing columns: {', '.join(missing_columns)}")

    train_x, test_x, train_y, test_y = train_test_split(
        data[FEATURES],
        data[TARGET],
        test_size=0.22,
        stratify=data[TARGET],
        random_state=seed,
    )
    results: dict[str, dict[str, float]] = {}
    pipelines: dict[str, Pipeline] = {}
    for model_name, estimator in _models(seed).items():
        pipeline = Pipeline(
            [("preprocessor", _preprocessor()), ("classifier", estimator)]
        )
        pipeline.fit(train_x, train_y)
        results[model_name] = _evaluate(test_y, pipeline.predict(test_x))
        pipelines[model_name] = pipeline

    best_model_name = max(results, key=lambda name: results[name]["f1_score"])
    bundle = {
        "model_name": best_model_name,
        "pipeline": pipelines[best_model_name],
        "features": FEATURES,
        "metrics": results,
    }
    model_path = Path(model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, model_path)

    summary = {"selected_model": best_model_name, "models": results}
    METRICS_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("Saved selected response model=%s path=%s", best_model_name, model_path)
    return summary
