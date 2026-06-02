"""Donor registration and maintenance service."""

from __future__ import annotations

import logging
from typing import Any

from app.database.repository import DonorRepository
from app.schemas.common import model_dump
from app.schemas.donor import DonorCreate, DonorUpdate

logger = logging.getLogger(__name__)


class DonorService:
    """Coordinate validated donor operations and audit logs."""

    def __init__(self, repository: DonorRepository | None = None) -> None:
        self.repository = repository or DonorRepository()

    def create(self, donor: DonorCreate) -> dict[str, Any]:
        created = self.repository.create(model_dump(donor))
        logger.info("Registered donor id=%s blood_group=%s city=%s", created["id"], created["blood_group"], created["city"])
        return created

    def list(self) -> list[dict[str, Any]]:
        return self.repository.list()

    def get(self, donor_id: int) -> dict[str, Any] | None:
        return self.repository.get(donor_id)

    def update(self, donor_id: int, donor: DonorUpdate) -> dict[str, Any] | None:
        payload = model_dump(donor, exclude_unset=True)
        updated = self.repository.update(donor_id, payload)
        if updated:
            logger.info("Updated donor id=%s", donor_id)
        return updated

    def delete(self, donor_id: int) -> bool:
        deleted = self.repository.delete(donor_id)
        if deleted:
            logger.info("Deleted donor id=%s", donor_id)
        return deleted
