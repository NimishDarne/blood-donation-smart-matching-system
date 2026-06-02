"""Red-cell blood compatibility rules."""

from __future__ import annotations

from app.models.domain import BLOOD_GROUPS

# Values are recipient groups that can receive red blood cells from each donor group.
COMPATIBLE_RECIPIENTS: dict[str, set[str]] = {
    "O-": {"O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"},
    "O+": {"O+", "A+", "B+", "AB+"},
    "A-": {"A-", "A+", "AB-", "AB+"},
    "A+": {"A+", "AB+"},
    "B-": {"B-", "B+", "AB-", "AB+"},
    "B+": {"B+", "AB+"},
    "AB-": {"AB-", "AB+"},
    "AB+": {"AB+"},
}


def is_compatible(donor_blood_group: str, recipient_blood_group: str) -> bool:
    """Return whether donor red cells are compatible with the recipient."""
    return recipient_blood_group in COMPATIBLE_RECIPIENTS.get(donor_blood_group, set())


def compatible_donor_groups(recipient_blood_group: str) -> list[str]:
    """Return donor groups suitable for one recipient group."""
    return [
        donor_group
        for donor_group in BLOOD_GROUPS
        if is_compatible(donor_group, recipient_blood_group)
    ]


def compatibility_matrix() -> list[dict[str, str | bool]]:
    """Return the full compatibility matrix for documentation or a UI table."""
    return [
        {
            "donor_blood_group": donor,
            "recipient_blood_group": recipient,
            "compatible": is_compatible(donor, recipient),
        }
        for donor in BLOOD_GROUPS
        for recipient in BLOOD_GROUPS
    ]
