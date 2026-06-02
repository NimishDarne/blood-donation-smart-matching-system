"""Geodesic distance calculations for donor ranking."""

from __future__ import annotations

from geopy.distance import geodesic


def distance_km(
    origin_latitude: float,
    origin_longitude: float,
    destination_latitude: float,
    destination_longitude: float,
) -> float:
    """Calculate surface distance in kilometers with geopy's geodesic model."""
    return round(
        geodesic(
            (origin_latitude, origin_longitude),
            (destination_latitude, destination_longitude),
        ).kilometers,
        2,
    )
