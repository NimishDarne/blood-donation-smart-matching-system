"""FastAPI endpoints for the blood donation system."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, status

from app.ml.predict import ModelNotTrainedError, PredictionService
from app.schemas.common import MessageResponse
from app.schemas.donor import DonorCreate, DonorResponse, DonorUpdate
from app.schemas.match import MatchRequest, MatchResponse, PredictionRequest, PredictionResponse
from app.schemas.request import (
    PatientRequestCreate,
    PatientRequestResponse,
    PatientRequestStatusUpdate,
)
from app.services.analytics import AnalyticsService
from app.services.compatibility import compatibility_matrix
from app.services.donor_service import DonorService
from app.services.matching import MatchingService
from app.services.request_service import RequestService

router = APIRouter()
donors = DonorService()
requests = RequestService()
matcher = MatchingService()
analytics = AnalyticsService()
predictions = PredictionService()


@router.get("/health", tags=["System"])
def health() -> dict[str, str]:
    """Return a lightweight service health check."""
    return {"status": "healthy"}


@router.post("/donors", response_model=DonorResponse, status_code=status.HTTP_201_CREATED, tags=["Donors"])
def create_donor(payload: DonorCreate) -> dict[str, Any]:
    return donors.create(payload)


@router.get("/donors", response_model=list[DonorResponse], tags=["Donors"])
def list_donors() -> list[dict[str, Any]]:
    return donors.list()


@router.get("/donors/{donor_id}", response_model=DonorResponse, tags=["Donors"])
def get_donor(donor_id: int) -> dict[str, Any]:
    donor = donors.get(donor_id)
    if donor is None:
        raise HTTPException(status_code=404, detail="Donor not found")
    return donor


@router.put("/donors/{donor_id}", response_model=DonorResponse, tags=["Donors"])
def update_donor(donor_id: int, payload: DonorUpdate) -> dict[str, Any]:
    donor = donors.update(donor_id, payload)
    if donor is None:
        raise HTTPException(status_code=404, detail="Donor not found")
    return donor


@router.delete("/donors/{donor_id}", response_model=MessageResponse, tags=["Donors"])
def delete_donor(donor_id: int) -> MessageResponse:
    if not donors.delete(donor_id):
        raise HTTPException(status_code=404, detail="Donor not found")
    return MessageResponse(message="Donor deleted")


@router.post("/requests", response_model=PatientRequestResponse, status_code=status.HTTP_201_CREATED, tags=["Requests"])
def create_request(payload: PatientRequestCreate) -> dict[str, Any]:
    return requests.create(payload)


@router.get("/requests", response_model=list[PatientRequestResponse], tags=["Requests"])
def list_requests() -> list[dict[str, Any]]:
    return requests.list()


@router.put("/requests/{request_id}/status", response_model=PatientRequestResponse, tags=["Requests"])
def update_request_status(
    request_id: int, payload: PatientRequestStatusUpdate
) -> dict[str, Any]:
    request = requests.update_status(request_id, payload.status)
    if request is None:
        raise HTTPException(status_code=404, detail="Request not found")
    return request


@router.post("/match", response_model=MatchResponse, tags=["Matching"])
def match_donors(payload: MatchRequest) -> dict[str, Any]:
    result = matcher.rank(payload.request_id, payload.limit)
    if result is None:
        raise HTTPException(status_code=404, detail="Request not found")
    return result


@router.get("/compatibility-matrix", tags=["Matching"])
def get_compatibility_matrix() -> list[dict[str, str | bool]]:
    return compatibility_matrix()


@router.get("/analytics", tags=["Analytics"])
def get_analytics() -> dict[str, Any]:
    return analytics.summary()


@router.post("/predict", response_model=PredictionResponse, tags=["Machine Learning"])
def predict_response(payload: PredictionRequest) -> dict[str, Any]:
    try:
        return predictions.predict(payload)
    except ModelNotTrainedError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
