"""Donor request and response schemas."""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.models.domain import BLOOD_GROUPS, GENDERS
from app.schemas.common import enum_value, validate_email, validate_phone


class DonorBase(BaseModel):
    """Fields shared by donor creation and API output."""

    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=18, le=65)
    gender: str
    blood_group: str
    phone: str
    email: str
    city: str = Field(min_length=2, max_length=100)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    last_donation_date: Optional[date] = None
    availability_status: bool = True
    previous_donations: int = Field(default=0, ge=0)

    @field_validator("gender")
    def validate_gender(cls, value: str) -> str:
        return enum_value(value.lower(), GENDERS, "gender")

    @field_validator("blood_group")
    def validate_blood_group(cls, value: str) -> str:
        return enum_value(value.upper(), BLOOD_GROUPS, "blood_group")

    @field_validator("phone")
    def donor_phone(cls, value: str) -> str:
        return validate_phone(value)

    @field_validator("email")
    def donor_email(cls, value: str) -> str:
        return validate_email(value)


class DonorCreate(DonorBase):
    """Payload used to register a donor."""


class DonorUpdate(BaseModel):
    """Fields that may be changed after registration."""

    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    age: Optional[int] = Field(default=None, ge=18, le=65)
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = Field(default=None, min_length=2, max_length=100)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    last_donation_date: Optional[date] = None
    availability_status: Optional[bool] = None
    previous_donations: Optional[int] = Field(default=None, ge=0)

    @field_validator("gender")
    def validate_gender(cls, value: Optional[str]) -> Optional[str]:
        return None if value is None else enum_value(value.lower(), GENDERS, "gender")

    @field_validator("blood_group")
    def validate_blood_group(cls, value: Optional[str]) -> Optional[str]:
        return None if value is None else enum_value(value.upper(), BLOOD_GROUPS, "blood_group")

    @field_validator("phone")
    def donor_phone(cls, value: Optional[str]) -> Optional[str]:
        return None if value is None else validate_phone(value)

    @field_validator("email")
    def donor_email(cls, value: Optional[str]) -> Optional[str]:
        return None if value is None else validate_email(value)


class DonorResponse(DonorBase):
    """Registered donor returned by the API."""

    id: int
    created_at: datetime
    updated_at: datetime
