"""Shared validation helpers and response schemas."""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel

PHONE_PATTERN = re.compile(r"^[0-9+() -]{7,20}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def enum_value(value: str, allowed: tuple[str, ...], field_name: str) -> str:
    """Normalize a string and validate it against an allowed set."""
    normalized = value.strip()
    if normalized not in allowed:
        raise ValueError(f"{field_name} must be one of: {', '.join(allowed)}")
    return normalized


def validate_phone(value: str) -> str:
    """Accept common phone-number punctuation while rejecting malformed input."""
    value = value.strip()
    if not PHONE_PATTERN.match(value):
        raise ValueError("phone number must contain 7 to 20 valid characters")
    return value


def validate_email(value: str) -> str:
    """Perform lightweight email validation without an optional dependency."""
    value = value.strip().lower()
    if not EMAIL_PATTERN.match(value):
        raise ValueError("email must be a valid address")
    return value


class MessageResponse(BaseModel):
    """Simple API acknowledgement."""

    message: str


def model_dump(model: BaseModel, **kwargs: Any) -> dict[str, Any]:
    """Support both Pydantic v1 and v2 when converting models to dictionaries."""
    if hasattr(model, "model_dump"):
        return model.model_dump(**kwargs)
    return model.dict(**kwargs)
