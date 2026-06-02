"""Unit tests for red-cell compatibility rules."""

from app.services.compatibility import compatibility_matrix, compatible_donor_groups, is_compatible


def test_o_negative_can_donate_to_every_group():
    recipients = [row for row in compatibility_matrix() if row["donor_blood_group"] == "O-"]
    assert len(recipients) == 8
    assert all(row["compatible"] for row in recipients)


def test_ab_positive_can_receive_from_every_group():
    assert len(compatible_donor_groups("AB+")) == 8


def test_ab_positive_cannot_donate_red_cells_to_o_negative():
    assert not is_compatible("AB+", "O-")
