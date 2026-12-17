from datetime import datetime

from pydantic import BaseModel, Field


class CreateResourceBookingRequest(BaseModel):
    resource_id: str
    booked_by: str = "user-faculty-01"
    start_time: datetime
    end_time: datetime
    purpose: str = Field(min_length=3, max_length=300)
