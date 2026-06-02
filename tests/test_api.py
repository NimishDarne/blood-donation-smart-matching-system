"""API tests covering the primary emergency-matching workflow."""

from fastapi.testclient import TestClient

from main import app


def test_health_endpoint():
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "healthy"}


def test_create_list_match_and_delete_donor():
    with TestClient(app) as client:
        donor = client.post(
            "/donors",
            json={
                "name": "API Donor",
                "age": 27,
                "gender": "female",
                "blood_group": "O-",
                "phone": "+91 9876504321",
                "email": "api@example.com",
                "city": "New Delhi",
                "latitude": 28.6139,
                "longitude": 77.2090,
                "availability_status": True,
                "previous_donations": 2,
            },
        )
        assert donor.status_code == 201
        donor_id = donor.json()["id"]
        assert len(client.get("/donors").json()) == 1

        request = client.post(
            "/requests",
            json={
                "patient_name": "API Patient",
                "blood_group_required": "AB+",
                "units": 1,
                "hospital_name": "API Hospital",
                "contact_number": "+91 9876508888",
                "city": "New Delhi",
                "latitude": 28.6200,
                "longitude": 77.2100,
                "urgency_level": "high",
            },
        )
        assert request.status_code == 201
        match = client.post("/match", json={"request_id": request.json()["id"]})
        assert match.status_code == 200
        assert match.json()["recommendations"][0]["donor_id"] == donor_id

        assert client.delete(f"/donors/{donor_id}").status_code == 200


def test_validation_error_is_user_friendly():
    with TestClient(app) as client:
        response = client.post("/donors", json={"name": "Incomplete"})
    assert response.status_code == 422
    assert response.json()["detail"]
