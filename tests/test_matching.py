"""Integration tests for transparent donor ranking."""

from datetime import date, timedelta

from app.schemas.donor import DonorCreate
from app.schemas.request import PatientRequestCreate
from app.services.donor_service import DonorService
from app.services.matching import MatchingService, is_eligible
from app.services.request_service import RequestService


def donor_payload(**overrides):
    payload = {
        "name": "Test Donor",
        "age": 30,
        "gender": "other",
        "blood_group": "O-",
        "phone": "+91 9876501234",
        "email": "donor@example.com",
        "city": "New Delhi",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "last_donation_date": date.today() - timedelta(days=120),
        "availability_status": True,
        "previous_donations": 3,
    }
    payload.update(overrides)
    return DonorCreate(**payload)


def request_payload():
    return PatientRequestCreate(
        patient_name="Patient One",
        blood_group_required="A+",
        units=1,
        hospital_name="City Hospital",
        contact_number="+91 9876509999",
        city="New Delhi",
        latitude=28.6200,
        longitude=77.2100,
        urgency_level="critical",
    )


def test_recent_donor_is_not_eligible():
    donor = donor_payload(last_donation_date=date.today() - timedelta(days=10))
    assert not is_eligible(donor.model_dump())


def test_matching_excludes_incompatible_unavailable_and_recent_donors():
    donors = DonorService()
    requests = RequestService()
    nearest = donors.create(donor_payload(name="Nearest", email="nearest@example.com"))
    donors.create(donor_payload(name="Unavailable", email="unavailable@example.com", availability_status=False))
    donors.create(donor_payload(name="Incompatible", email="incompatible@example.com", blood_group="B+"))
    donors.create(donor_payload(name="Too Recent", email="recent@example.com", last_donation_date=date.today() - timedelta(days=20)))
    request = requests.create(request_payload())

    result = MatchingService().rank(request["id"])

    assert result is not None
    assert result["excluded_donors"] == 3
    assert [match["donor_id"] for match in result["recommendations"]] == [nearest["id"]]
    assert result["recommendations"][0]["score_breakdown"]["blood_compatibility"] == 25.0
