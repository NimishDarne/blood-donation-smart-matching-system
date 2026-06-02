"""Dashboard analytics service."""

from __future__ import annotations

from typing import Any

from app.database.repository import AnalyticsRepository


class AnalyticsService:
    """Expose dashboard aggregates behind a stable service boundary."""

    def __init__(self, repository: AnalyticsRepository | None = None) -> None:
        self.repository = repository or AnalyticsRepository()

    def summary(self) -> dict[str, Any]:
        return self.repository.summary()
