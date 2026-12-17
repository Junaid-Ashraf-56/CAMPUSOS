from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CampusResourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    resource_type: str
    capacity: int
    department: str
    location: str
    amenities: str


class ResourceBookingResponse(BaseModel):
    id: str
    resource_id: str
    resource_name: str
    resource_type: str
    booked_by: str
    booker_name: str
    start_time: datetime
    end_time: datetime
    purpose: str
    status: str


class AlternativeSlotSuggestion(BaseModel):
    resource_id: str
    resource_name: str
    start_time: datetime
    end_time: datetime
    reason: str


class BookingConflictResponse(BaseModel):
    detail: str
    conflicting_booking: ResourceBookingResponse
    suggested_next_slot: AlternativeSlotSuggestion
    alternative_rooms: list[AlternativeSlotSuggestion]
