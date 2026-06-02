"""Transparent donor ranking for emergency blood requests."""

from __future__ import annotations

import json
import logging
from datetime import date
from typing import Any

from app.database.repository import DonorRepository, MatchRepository, RequestRepository
from app.services.compatibility import is_compatible
from app.services.distance import distance_km
from app.utils.config import MAX_RECOMMENDATION_DISTANCE_KM, MIN_DAYS_BETWEEN_DONATIONS

logger = logging.getLogger(__name__)


def days_since(donation_date: str | date | None, today: date | None = None) -> int | None:
    """Return days since a donation, or None for a first-time donor."""
    if not donation_date:
        return None
    parsed_date = (
        donation_date if isinstance(donation_date, date) else date.fromisoformat(donation_date)
    )
    return ((today or date.today()) - parsed_date).days


def is_eligible(donor: dict[str, Any], today: date | None = None) -> bool:
    """Apply the project-level age and donation interval eligibility rule."""
    elapsed_days = days_since(donor.get("last_donation_date"), today)
    return (
        18 <= int(donor["age"]) <= 65
        and (elapsed_days is None or elapsed_days >= MIN_DAYS_BETWEEN_DONATIONS)
    )


def _score_donor(donor: dict[str, Any], request: dict[str, Any]) -> dict[str, Any]:
    distance = distance_km(
        request["latitude"],
        request["longitude"],
        donor["latitude"],
        donor["longitude"],
    )
    distance_points = max(0.0, 25.0 * (1 - distance / MAX_RECOMMENDATION_DISTANCE_KM))
    history_points = min(int(donor["previous_donations"]), 5) * 2.0
    breakdown = {
        "blood_compatibility": 25.0,
        "distance": round(distance_points, 2),
        "availability": 20.0,
        "donation_eligibility": 20.0,
        "donation_history": history_points,
    }
    score = round(sum(breakdown.values()), 2)
    explanation = (
        f"Compatible {donor['blood_group']} donor; {distance:.2f} km from the hospital; "
        f"available and donation-eligible; {donor['previous_donations']} previous donations."
    )
    return {
        "donor_id": donor["id"],
        "donor_name": donor["name"],
        "blood_group": donor["blood_group"],
        "phone": donor["phone"],
        "city": donor["city"],
        "distance_km": distance,
        "score": score,
        "score_breakdown": breakdown,
        "explanation": explanation,
    }


class MatchingService:
    """Filter unsuitable donors, score qualified donors, and persist the ranking."""

    def __init__(
        self,
        donor_repository: DonorRepository | None = None,
        request_repository: RequestRepository | None = None,
        match_repository: MatchRepository | None = None,
    ) -> None:
        self.donor_repository = donor_repository or DonorRepository()
        self.request_repository = request_repository or RequestRepository()
        self.match_repository = match_repository or MatchRepository()

    def rank(self, request_id: int, limit: int = 10) -> dict[str, Any] | None:
        request = self.request_repository.get(request_id)
        if request is None:
            return None

        donors = self.donor_repository.list()
        qualified = [
            donor
            for donor in donors
            if is_compatible(donor["blood_group"], request["blood_group_required"])
            and bool(donor["availability_status"])
            and is_eligible(donor)
        ]
        recommendations = sorted(
            (_score_donor(donor, request) for donor in qualified),
            key=lambda donor: (-donor["score"], donor["distance_km"]),
        )[:limit]
        persisted_matches = [
            {
                "request_id": request_id,
                "donor_id": match["donor_id"],
                "score": match["score"],
                "distance_km": match["distance_km"],
                "explanation": json.dumps(match["score_breakdown"]),
            }
            for match in recommendations
        ]
        self.match_repository.replace_for_request(request_id, persisted_matches)
        logger.info(
            "Generated %s donor matches for request id=%s", len(recommendations), request_id
        )
        return {
            "request_id": request_id,
            "patient_name": request["patient_name"],
            "required_blood_group": request["blood_group_required"],
            "recommendations": recommendations,
            "excluded_donors": len(donors) - len(qualified),
        }
