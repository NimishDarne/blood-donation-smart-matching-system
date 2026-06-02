"""Load idempotent sample donors, requests, and donation history."""

from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

from app.database.init_db import initialize_database
from app.database.repository import add_donation_history
from app.schemas.donor import DonorCreate
from app.schemas.request import PatientRequestCreate
from app.services.donor_service import DonorService
from app.services.request_service import RequestService
from app.utils.config import DATA_DIR


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def load_samples() -> tuple[int, int]:
    """Insert samples once so repeated setup commands remain safe."""
    initialize_database()
    donor_service = DonorService()
    request_service = RequestService()
    if donor_service.list() or request_service.list():
        return 0, 0

    donor_count = 0
    for row in _rows(DATA_DIR / "sample_donors.csv"):
        donor = donor_service.create(
            DonorCreate(
                **{
                    **row,
                    "age": int(row["age"]),
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "availability_status": row["availability_status"].lower() == "true",
                    "previous_donations": int(row["previous_donations"]),
                    "last_donation_date": row["last_donation_date"] or None,
                }
            )
        )
        for donation_number in range(int(row["previous_donations"])):
            donation_date = date.today() - timedelta(days=120 * (donation_number + 1))
            add_donation_history(donor["id"], donation_date.isoformat())
        donor_count += 1

    request_count = 0
    for row in _rows(DATA_DIR / "sample_requests.csv"):
        request_service.create(
            PatientRequestCreate(
                **{
                    **row,
                    "units": int(row["units"]),
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                }
            )
        )
        request_count += 1
    return donor_count, request_count


if __name__ == "__main__":
    donors, requests = load_samples()
    print(f"Loaded {donors} donors and {requests} requests")
