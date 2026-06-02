"""Patient blood-request workflow service."""

from __future__ import annotations

import logging
from typing import Any

from app.database.repository import RequestRepository
from app.schemas.common import model_dump
from app.schemas.request import PatientRequestCreate

logger = logging.getLogger(__name__)


class RequestService:
    """Coordinate request creation and lifecycle transitions."""

    def __init__(self, repository: RequestRepository | None = None) -> None:
        self.repository = repository or RequestRepository()

    def create(self, request: PatientRequestCreate) -> dict[str, Any]:
        created = self.repository.create(model_dump(request))
        logger.info(
            "Created blood request id=%s blood_group=%s urgency=%s",
            created["id"],
            created["blood_group_required"],
            created["urgency_level"],
        )
        return created

    def list(self) -> list[dict[str, Any]]:
        return self.repository.list()

    def get(self, request_id: int) -> dict[str, Any] | None:
        return self.repository.get(request_id)

    def update_status(self, request_id: int, status: str) -> dict[str, Any] | None:
        updated = self.repository.update_status(request_id, status)
        if updated:
            logger.info("Updated request id=%s status=%s", request_id, status)
        return updated
