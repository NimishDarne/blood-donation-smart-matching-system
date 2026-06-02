"""Centralized paths and runtime settings."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
MODEL_DIR = PROJECT_ROOT / "models"
LOG_DIR = PROJECT_ROOT / "logs"

DATABASE_PATH = Path(
    os.getenv("BLOOD_DONATION_DB", str(DATA_DIR / "blood_donation.db"))
)
MODEL_PATH = Path(os.getenv("BLOOD_DONATION_MODEL", str(MODEL_DIR / "response_model.joblib")))
METRICS_PATH = MODEL_DIR / "metrics.json"

API_BASE_URL = os.getenv("BLOOD_DONATION_API_URL", "http://127.0.0.1:8000")

MIN_DONATION_AGE = 18
MAX_DONATION_AGE = 65
MIN_DAYS_BETWEEN_DONATIONS = 90
MAX_RECOMMENDATION_DISTANCE_KM = 100.0


def ensure_runtime_directories() -> None:
    """Create directories needed by the database, logs, and model artifacts."""
    for directory in (DATA_DIR, MODEL_DIR, LOG_DIR):
        directory.mkdir(parents=True, exist_ok=True)
