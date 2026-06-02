"""Small repository layer that keeps SQL out of API handlers."""

from __future__ import annotations

import json
from datetime import date, datetime
from typing import Any

from app.database.connection import database_session


def _serialize(value: Any) -> Any:
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, bool):
        return int(value)
    return value


def _serialized_values(payload: dict[str, Any]) -> dict[str, Any]:
    return {key: _serialize(value) for key, value in payload.items()}


def _row_to_dict(row: Any) -> dict[str, Any] | None:
    return None if row is None else dict(row)


class DonorRepository:
    """Persistence operations for donor records."""

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        values = _serialized_values(payload)
        columns = ", ".join(values)
        placeholders = ", ".join(f":{key}" for key in values)
        with database_session() as connection:
            cursor = connection.execute(
                f"INSERT INTO donors ({columns}) VALUES ({placeholders})", values
            )
            donor_id = cursor.lastrowid
            row = connection.execute("SELECT * FROM donors WHERE id = ?", (donor_id,)).fetchone()
        return dict(row)

    def list(self) -> list[dict[str, Any]]:
        with database_session() as connection:
            rows = connection.execute("SELECT * FROM donors ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]

    def get(self, donor_id: int) -> dict[str, Any] | None:
        with database_session() as connection:
            row = connection.execute("SELECT * FROM donors WHERE id = ?", (donor_id,)).fetchone()
        return _row_to_dict(row)

    def update(self, donor_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
        values = _serialized_values(payload)
        if not values:
            return self.get(donor_id)
        values["donor_id"] = donor_id
        assignments = ", ".join(f"{key} = :{key}" for key in payload)
        with database_session() as connection:
            connection.execute(
                f"UPDATE donors SET {assignments}, updated_at = CURRENT_TIMESTAMP "
                "WHERE id = :donor_id",
                values,
            )
            row = connection.execute("SELECT * FROM donors WHERE id = ?", (donor_id,)).fetchone()
        return _row_to_dict(row)

    def delete(self, donor_id: int) -> bool:
        with database_session() as connection:
            cursor = connection.execute("DELETE FROM donors WHERE id = ?", (donor_id,))
        return cursor.rowcount > 0


class RequestRepository:
    """Persistence operations for patient blood requests."""

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        values = _serialized_values(payload)
        columns = ", ".join(values)
        placeholders = ", ".join(f":{key}" for key in values)
        with database_session() as connection:
            cursor = connection.execute(
                f"INSERT INTO patient_requests ({columns}) VALUES ({placeholders})", values
            )
            request_id = cursor.lastrowid
            row = connection.execute(
                "SELECT * FROM patient_requests WHERE id = ?", (request_id,)
            ).fetchone()
        return dict(row)

    def list(self) -> list[dict[str, Any]]:
        with database_session() as connection:
            rows = connection.execute(
                "SELECT * FROM patient_requests ORDER BY created_at DESC, id DESC"
            ).fetchall()
        return [dict(row) for row in rows]

    def get(self, request_id: int) -> dict[str, Any] | None:
        with database_session() as connection:
            row = connection.execute(
                "SELECT * FROM patient_requests WHERE id = ?", (request_id,)
            ).fetchone()
        return _row_to_dict(row)

    def update_status(self, request_id: int, status: str) -> dict[str, Any] | None:
        with database_session() as connection:
            connection.execute(
                "UPDATE patient_requests SET status = ?, updated_at = CURRENT_TIMESTAMP "
                "WHERE id = ?",
                (status, request_id),
            )
            row = connection.execute(
                "SELECT * FROM patient_requests WHERE id = ?", (request_id,)
            ).fetchone()
        return _row_to_dict(row)


class MatchRepository:
    """Persistence operations for generated donor matches."""

    def replace_for_request(self, request_id: int, matches: list[dict[str, Any]]) -> None:
        with database_session() as connection:
            connection.execute("DELETE FROM matches WHERE request_id = ?", (request_id,))
            connection.executemany(
                "INSERT INTO matches "
                "(request_id, donor_id, score, distance_km, explanation) "
                "VALUES (:request_id, :donor_id, :score, :distance_km, :explanation)",
                matches,
            )


class PredictionRepository:
    """Persistence operations for ML inference audit records."""

    def create(
        self,
        donor_id: int | None,
        request_id: int | None,
        probability: float,
        prediction: int,
    ) -> None:
        with database_session() as connection:
            connection.execute(
                "INSERT INTO predictions (donor_id, request_id, probability, prediction) "
                "VALUES (?, ?, ?, ?)",
                (donor_id, request_id, probability, prediction),
            )


class AnalyticsRepository:
    """Read-only aggregate queries for the dashboard."""

    def summary(self) -> dict[str, Any]:
        with database_session() as connection:
            totals = connection.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM donors) AS total_donors,
                    (SELECT COUNT(*) FROM donors WHERE availability_status = 1) AS available_donors,
                    (SELECT COUNT(*) FROM patient_requests) AS requests_created,
                    (SELECT COUNT(*) FROM patient_requests WHERE status = 'fulfilled') AS requests_fulfilled
                """
            ).fetchone()
            blood_groups = connection.execute(
                "SELECT blood_group, COUNT(*) AS count FROM donors "
                "GROUP BY blood_group ORDER BY blood_group"
            ).fetchall()
            cities = connection.execute(
                "SELECT city, COUNT(*) AS count FROM donors GROUP BY city "
                "ORDER BY count DESC, city LIMIT 10"
            ).fetchall()
            trends = connection.execute(
                "SELECT SUBSTR(donation_date, 1, 7) AS month, SUM(units) AS units "
                "FROM donation_history GROUP BY month ORDER BY month"
            ).fetchall()
        return {
            **dict(totals),
            "blood_group_distribution": [dict(row) for row in blood_groups],
            "top_cities": [dict(row) for row in cities],
            "monthly_donation_trends": [dict(row) for row in trends],
        }


def add_donation_history(donor_id: int, donation_date: str, units: int = 1) -> None:
    """Insert a historical donation used by analytics."""
    with database_session() as connection:
        connection.execute(
            "INSERT INTO donation_history (donor_id, donation_date, units) VALUES (?, ?, ?)",
            (donor_id, donation_date, units),
        )
