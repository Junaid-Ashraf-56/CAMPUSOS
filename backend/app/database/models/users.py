import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_role", "role"),
        Index("ix_users_department", "department"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(160), unique=True, nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(32), nullable=False)  # student, faculty, staff, admin
    department: Mapped[str] = mapped_column(String(120), nullable=False)
    student_roll_no: Mapped[str | None] = mapped_column(String(40), nullable=True)
    fee_cleared: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    disciplinary_clear: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    service_requests: Mapped[list["ServiceRequest"]] = relationship(
        "ServiceRequest", back_populates="student", foreign_keys="ServiceRequest.student_id"
    )
    academic_records: Mapped[list["AcademicRecord"]] = relationship(
        "AcademicRecord", back_populates="student"
    )
    support_plans: Mapped[list["SupportPlan"]] = relationship(
        "SupportPlan", back_populates="student", foreign_keys="SupportPlan.student_id"
    )
    resource_bookings: Mapped[list["ResourceBooking"]] = relationship(
        "ResourceBooking", back_populates="booker"
    )
