import uuid
from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, Float, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.db import Base


class WorkloadHistory(Base):
    __tablename__ = "workload_history"
    __table_args__ = (
        Index("ix_workload_history_dept_date", "department", "date"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    date: Mapped[date] = mapped_column(Date, nullable=False)
    department: Mapped[str] = mapped_column(String(120), nullable=False)
    event_type: Mapped[str] = mapped_column(
        String(40), default="normal", nullable=False
    )  # admission, registration, exam, normal
    request_count: Mapped[int] = mapped_column(Integer, nullable=False)
    office_capacity: Mapped[int] = mapped_column(Integer, nullable=False)


class WorkloadForecast(Base):
    __tablename__ = "workload_forecasts"
    __table_args__ = (
        Index("ix_workload_forecasts_dept_date", "department", "forecast_date"),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    department: Mapped[str] = mapped_column(String(120), nullable=False)
    forecast_date: Mapped[date] = mapped_column(Date, nullable=False)
    predicted_count: Mapped[int] = mapped_column(Integer, nullable=False)
    office_capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    utilization_pct: Mapped[float] = mapped_column(Float, nullable=False)
    is_overcrowded: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    event_hint: Mapped[str] = mapped_column(String(40), default="normal", nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
