from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.interactors.resources.book_resource import BookResourceInteractor
from app.schemas.resources.request import CreateResourceBookingRequest
from app.schemas.resources.response import CampusResourceResponse, ResourceBookingResponse

router = APIRouter(prefix="/api/resources", tags=["Campus Resource Management"])


@router.get("", response_model=list[CampusResourceResponse])
def list_resources(
    resource_type: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[CampusResourceResponse]:
    return BookResourceInteractor(db).list_resources(resource_type=resource_type)


@router.get("/bookings", response_model=list[ResourceBookingResponse])
def list_bookings(
    resource_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[ResourceBookingResponse]:
    return BookResourceInteractor(db).list_bookings(resource_id=resource_id)


@router.post("/bookings", response_model=ResourceBookingResponse, status_code=201)
def create_booking(
    payload: CreateResourceBookingRequest, db: Session = Depends(get_db)
) -> ResourceBookingResponse:
    return BookResourceInteractor(db).execute(payload=payload)
