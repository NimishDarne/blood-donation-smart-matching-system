"""Patient blood-request schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.models.domain import BLOOD_GROUPS, REQUEST_STATUSES, URGENCY_LEVELS
from app.schemas.common import enum_value, validate_phone


class PatientRequestCreate(BaseModel):
    """Payload used to create an emergency blood request."""

    patient_name: str = Field(min_length=2, max_length=100)
    blood_group_required: str
    units: int = Field(ge=1, le=20)
    hospital_name: str = Field(min_length=2, max_length=150)
    contact_number: str
    city: str = Field(min_length=2, max_length=100)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    urgency_level: str

    @field_validator("blood_group_required")
    def validate_blood_group(cls, value: str) -> str:
        return enum_value(value.upper(), BLOOD_GROUPS, "blood_group_required")

    @field_validator("contact_number")
    def request_phone(cls, value: str) -> str:
        return validate_phone(value)

    @field_validator("urgency_level")
    def validate_urgency(cls, value: str) -> str:
        return enum_value(value.lower(), URGENCY_LEVELS, "urgency_level")


class PatientRequestStatusUpdate(BaseModel):
    """Payload used to move a blood request through its lifecycle."""

    status: str

    @field_validator("status")
    def validate_status(cls, value: str) -> str:
        return enum_value(value.lower(), REQUEST_STATUSES, "status")


class PatientRequestResponse(PatientRequestCreate):
    """Persisted patient request returned by the API."""

    id: int
    status: str
    created_at: datetime
    updated_at: datetime
