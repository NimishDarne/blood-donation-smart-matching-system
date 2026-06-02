"""Smart matching and response-prediction schemas."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.models.domain import BLOOD_GROUPS
from app.schemas.common import enum_value


class MatchRequest(BaseModel):
    """Ask the ranking engine for donors suitable for one request."""

    request_id: int = Field(gt=0)
    limit: int = Field(default=10, ge=1, le=100)


class MatchRecommendation(BaseModel):
    """One ranked donor and a transparent score breakdown."""

    donor_id: int
    donor_name: str
    blood_group: str
    phone: str
    city: str
    distance_km: float
    score: float
    score_breakdown: dict[str, float]
    explanation: str


class MatchResponse(BaseModel):
    """Ranked donors returned for a patient request."""

    request_id: int
    patient_name: str
    required_blood_group: str
    recommendations: list[MatchRecommendation]
    excluded_donors: int


class PredictionRequest(BaseModel):
    """Features used by the trained response-prediction model."""

    donor_id: Optional[int] = None
    request_id: Optional[int] = None
    age: int = Field(ge=18, le=65)
    blood_group: str
    distance: float = Field(ge=0)
    previous_donations: int = Field(ge=0)
    availability: bool
    days_since_last_donation: int = Field(ge=0)

    @field_validator("blood_group")
    def validate_blood_group(cls, value: str) -> str:
        return enum_value(value.upper(), BLOOD_GROUPS, "blood_group")


class PredictionResponse(BaseModel):
    """Human-readable donor-response prediction."""

    prediction: str
    probability: float
    explanation: dict[str, Any]
