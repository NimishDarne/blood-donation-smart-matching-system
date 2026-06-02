"""Unit tests for distance calculations."""

from app.services.distance import distance_km


def test_same_location_has_zero_distance():
    assert distance_km(28.6139, 77.2090, 28.6139, 77.2090) == 0.0


def test_delhi_to_noida_is_a_realistic_distance():
    distance = distance_km(28.6139, 77.2090, 28.5355, 77.3910)
    assert 15 < distance < 25
