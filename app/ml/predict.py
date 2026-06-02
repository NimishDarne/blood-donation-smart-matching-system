"""Inference service for trained donor response models."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from app.database.repository import PredictionRepository
from app.ml.explain import explain_prediction
from app.schemas.common import model_dump
from app.schemas.match import PredictionRequest
from app.utils.config import MODEL_PATH

logger = logging.getLogger(__name__)


class ModelNotTrainedError(RuntimeError):
    """Raised when inference is requested before a model artifact exists."""


class PredictionService:
    """Load the saved model, predict response probability, and record the result."""

    def __init__(
        self,
        model_path: Path | str = MODEL_PATH,
        repository: PredictionRepository | None = None,
    ) -> None:
        self.model_path = Path(model_path)
        self.repository = repository or PredictionRepository()

    def predict(self, request: PredictionRequest) -> dict[str, Any]:
        if not self.model_path.exists():
            raise ModelNotTrainedError(
                "Response model is not trained. Run: python -m scripts.train_model"
            )
        bundle = joblib.load(self.model_path)
        payload = model_dump(request)
        row = pd.DataFrame([{feature: payload[feature] for feature in bundle["features"]}])
        probability = float(bundle["pipeline"].predict_proba(row)[0][1])
        prediction = int(probability >= 0.5)
        explanation = explain_prediction(bundle["pipeline"], row)
        self.repository.create(
            request.donor_id, request.request_id, probability, prediction
        )
        logger.info(
            "Predicted donor response donor_id=%s probability=%.4f",
            request.donor_id,
            probability,
        )
        return {
            "prediction": "Likely To Respond" if prediction else "Not Likely To Respond",
            "probability": round(probability, 4),
            "explanation": explanation,
        }
