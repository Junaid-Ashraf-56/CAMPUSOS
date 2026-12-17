import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Index, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


class AcademicRecord(Base):
    __tablename__ = "academic_records"
    __table_args__ = (
        Index("ix_academic_records_student_id", "student_id"),
        Index("ix_academic_records_risk_level", "risk_level"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    semester: Mapped[str] = mapped_column(String(40), nullable=False)
    gpa: Mapped[float] = mapped_column(Float, nullable=False)
    attendance_rate: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100
    credits_completed: Mapped[int] = mapped_column(default=60, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)  # low, medium, high
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    student: Mapped["User"] = relationship("User", back_populates="academic_records")


class SupportPlan(Base):
    __tablename__ = "support_plans"
    __table_args__ = (Index("ix_support_plans_student_id", "student_id"),)

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    advisor_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    action_items: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    recommended_resources: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    student: Mapped["User"] = relationship(
        "User", back_populates="support_plans", foreign_keys=[student_id]
    )
    advisor: Mapped["User | None"] = relationship("User", foreign_keys=[advisor_id])
