from datetime import datetime

from sqlalchemy import and_, select
from sqlalchemy.orm import Session, joinedload

from app.database.models.resources import CampusResource, ResourceBooking


class ResourceRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_resources(self, resource_type: str | None = None) -> list[CampusResource]:
        stmt = select(CampusResource).order_by(
            CampusResource.resource_type.asc(), CampusResource.name.asc()
        )
        if resource_type:
            stmt = stmt.where(CampusResource.resource_type == resource_type)
        return list(self.db.scalars(stmt).all())

    def get_resource_by_id(self, resource_id: str) -> CampusResource | None:
        return self.db.get(CampusResource, resource_id)

    def create_resource(self, resource: CampusResource) -> CampusResource:
        self.db.add(resource)
        self.db.flush()
        return resource

    def list_bookings(
        self,
        resource_id: str | None = None,
        status: str | None = "confirmed",
    ) -> list[ResourceBooking]:
        stmt = (
            select(ResourceBooking)
            .options(
                joinedload(ResourceBooking.resource),
                joinedload(ResourceBooking.booker),
            )
            .order_by(ResourceBooking.start_time.asc())
        )
        if resource_id:
            stmt = stmt.where(ResourceBooking.resource_id == resource_id)
        if status:
            stmt = stmt.where(ResourceBooking.status == status)
        return list(self.db.scalars(stmt).all())

    def find_overlapping_bookings(
        self,
        resource_id: str,
        start_time: datetime,
        end_time: datetime,
    ) -> list[ResourceBooking]:
        stmt = (
            select(ResourceBooking)
            .options(joinedload(ResourceBooking.booker), joinedload(ResourceBooking.resource))
            .where(
                and_(
                    ResourceBooking.resource_id == resource_id,
                    ResourceBooking.status == "confirmed",
                    ResourceBooking.start_time < end_time,
                    ResourceBooking.end_time > start_time,
                )
            )
            .order_by(ResourceBooking.start_time.asc())
        )
        return list(self.db.scalars(stmt).all())

    def find_bookings_for_resource_after(
        self,
        resource_id: str,
        after_time: datetime,
    ) -> list[ResourceBooking]:
        stmt = (
            select(ResourceBooking)
            .where(
                and_(
                    ResourceBooking.resource_id == resource_id,
                    ResourceBooking.status == "confirmed",
                    ResourceBooking.end_time > after_time,
                )
            )
            .order_by(ResourceBooking.start_time.asc())
        )
        return list(self.db.scalars(stmt).all())

    def create_booking(self, booking: ResourceBooking) -> ResourceBooking:
        self.db.add(booking)
        self.db.flush()
        return booking
