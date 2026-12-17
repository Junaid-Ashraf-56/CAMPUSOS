import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


class CampusResource(Base):
    __tablename__ = "campus_resources"
    __table_args__ = (Index("ix_campus_resources_type", "resource_type"),)

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    resource_type: Mapped[str] = mapped_column(
        String(40), nullable=False
    )  # classroom, lab, equipment
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    department: Mapped[str] = mapped_column(String(120), nullable=False)
    location: Mapped[str] = mapped_column(String(120), default="Main Campus", nullable=False)
    amenities: Mapped[str] = mapped_column(String(255), default="", nullable=False)

    bookings: Mapped[list["ResourceBooking"]] = relationship(
        "ResourceBooking", back_populates="resource", cascade="all, delete-orphan"
    )


class ResourceBooking(Base):
    __tablename__ = "resource_bookings"
    __table_args__ = (
        Index("ix_resource_bookings_resource_time", "resource_id", "start_time", "end_time"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    resource_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("campus_resources.id", ondelete="CASCADE"), nullable=False
    )
    booked_by: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default="confirmed", nullable=False
    )  # confirmed, cancelled
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    resource: Mapped["CampusResource"] = relationship(
        "CampusResource", back_populates="bookings"
    )
    booker: Mapped["User"] = relationship("User", back_populates="resource_bookings")
