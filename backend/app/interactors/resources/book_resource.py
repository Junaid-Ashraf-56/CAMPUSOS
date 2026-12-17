from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.models.resources import ResourceBooking
from app.database.repositories.resources import ResourceRepository
from app.database.repositories.users import UserRepository
from app.schemas.resources.request import CreateResourceBookingRequest
from app.schemas.resources.response import (
    AlternativeSlotSuggestion,
    BookingConflictResponse,
    CampusResourceResponse,
    ResourceBookingResponse,
)
from app.utils.datetime import ensure_utc


class BookResourceInteractor:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ResourceRepository(db)
        self.user_repo = UserRepository(db)

    def list_resources(self, resource_type: str | None = None) -> list[CampusResourceResponse]:
        return [
            CampusResourceResponse.model_validate(r)
            for r in self.repo.list_resources(resource_type=resource_type)
        ]

    def list_bookings(self, resource_id: str | None = None) -> list[ResourceBookingResponse]:
        bookings = self.repo.list_bookings(resource_id=resource_id)
        return [self._serialize_booking(b) for b in bookings]

    def execute(self, payload: CreateResourceBookingRequest) -> ResourceBookingResponse:
        start_time = ensure_utc(payload.start_time)
        end_time = ensure_utc(payload.end_time)

        if end_time <= start_time:
            raise HTTPException(
                status_code=422, detail="Booking end_time must be after start_time."
            )

        resource = self.repo.get_resource_by_id(payload.resource_id)
        if resource is None:
            raise HTTPException(status_code=404, detail="Campus resource not found.")

        booker = self.user_repo.get_by_id(payload.booked_by)
        if booker is None:
            raise HTTPException(status_code=404, detail="Booking user not found.")

        overlaps = self.repo.find_overlapping_bookings(
            resource_id=resource.id, start_time=start_time, end_time=end_time
        )
        if overlaps:
            duration = end_time - start_time
            next_start, next_end = self._find_next_free_slot(
                resource_id=resource.id,
                requested_start=start_time,
                duration=duration,
            )
            suggested_slot = AlternativeSlotSuggestion(
                resource_id=resource.id,
                resource_name=resource.name,
                start_time=next_start,
                end_time=next_end,
                reason=f"Next conflict-free slot for {resource.name}",
            )

            alt_rooms: list[AlternativeSlotSuggestion] = []
            for candidate in self.repo.list_resources(resource_type=resource.resource_type):
                if candidate.id == resource.id:
                    continue
                cand_overlaps = self.repo.find_overlapping_bookings(
                    resource_id=candidate.id, start_time=start_time, end_time=end_time
                )
                if not cand_overlaps:
                    alt_rooms.append(
                        AlternativeSlotSuggestion(
                            resource_id=candidate.id,
                            resource_name=candidate.name,
                            start_time=start_time,
                            end_time=end_time,
                            reason=f"Available at your exact requested time (Capacity {candidate.capacity})",
                        )
                    )

            conflict_body = BookingConflictResponse(
                detail=(
                    f"Scheduling conflict detected: {resource.name} is already booked "
                    f"for '{overlaps[0].purpose}'."
                ),
                conflicting_booking=self._serialize_booking(overlaps[0]),
                suggested_next_slot=suggested_slot,
                alternative_rooms=alt_rooms,
            )
            raise HTTPException(status_code=409, detail=conflict_body.model_dump(mode="json"))

        booking = ResourceBooking(
            resource_id=resource.id,
            booked_by=booker.id,
            start_time=start_time,
            end_time=end_time,
            purpose=payload.purpose,
            status="confirmed",
        )
        self.repo.create_booking(booking)
        self.db.commit()

        # Reload with relationships
        all_for_res = self.repo.list_bookings(resource_id=resource.id)
        created = next((b for b in all_for_res if b.id == booking.id), None)
        if created:
            return self._serialize_booking(created)

        return ResourceBookingResponse(
            id=booking.id,
            resource_id=resource.id,
            resource_name=resource.name,
            resource_type=resource.resource_type,
            booked_by=booker.id,
            booker_name=booker.name,
            start_time=booking.start_time,
            end_time=booking.end_time,
            purpose=booking.purpose,
            status=booking.status,
        )

    def _find_next_free_slot(
        self, resource_id: str, requested_start: datetime, duration: timedelta
    ) -> tuple[datetime, datetime]:
        upcoming = self.repo.find_bookings_for_resource_after(
            resource_id=resource_id, after_time=requested_start
        )
        candidate_start = requested_start
        for booking in upcoming:
            b_start = ensure_utc(booking.start_time)
            b_end = ensure_utc(booking.end_time)
            candidate_end = candidate_start + duration
            if candidate_end <= b_start:
                break
            if candidate_start < b_end:
                candidate_start = b_end
        return candidate_start, candidate_start + duration

    @staticmethod
    def _serialize_booking(booking: ResourceBooking) -> ResourceBookingResponse:
        return ResourceBookingResponse(
            id=booking.id,
            resource_id=booking.resource_id,
            resource_name=booking.resource.name if booking.resource else "Resource",
            resource_type=booking.resource.resource_type if booking.resource else "room",
            booked_by=booking.booked_by,
            booker_name=booking.booker.name if booking.booker else "Faculty",
            start_time=booking.start_time,
            end_time=booking.end_time,
            purpose=booking.purpose,
            status=booking.status,
        )
