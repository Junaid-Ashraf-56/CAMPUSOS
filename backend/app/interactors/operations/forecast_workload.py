from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.models.operations import WorkloadForecast
from app.database.repositories.operations import OperationsRepository
from app.schemas.operations.response import (
    ForecastPointResponse,
    HistoricalPointResponse,
    WorkloadForecastResponse,
)
from app.services.forecaster import WorkloadForecasterService
from app.services.llm import LLMService


class ForecastWorkloadInteractor:
    def __init__(self, db: Session):
        self.db = db
        self.repo = OperationsRepository(db)
        self.forecaster = WorkloadForecasterService()
        self.llm = LLMService()

    def execute(self, department: str = "Registrar", days: int = 14) -> WorkloadForecastResponse:
        available_depts = self.repo.list_departments()
        history = self.repo.get_history_by_department(department)
        if not history:
            raise HTTPException(
                status_code=404,
                detail=f"No workload history found for department '{department}'. Available: {available_depts}",
            )

        forecast_points = self.forecaster.forecast(history=history, days=days)
        office_capacity = history[-1].office_capacity

        # Persist fresh forecast rows
        forecast_models = [
            WorkloadForecast(
                department=department,
                forecast_date=pt["date"],
                predicted_count=pt["predicted_count"],
                office_capacity=pt["office_capacity"],
                utilization_pct=pt["utilization_pct"],
                is_overcrowded=pt["is_overcrowded"],
                event_hint=pt["event_hint"],
            )
            for pt in forecast_points
        ]
        self.repo.replace_forecasts(department=department, forecasts=forecast_models)
        self.db.commit()

        overcrowded = [
            {"date": pt["date"].isoformat(), "predicted_count": pt["predicted_count"]}
            for pt in forecast_points
            if pt["is_overcrowded"]
        ]
        peak_count = max((pt["predicted_count"] for pt in forecast_points), default=0)

        recommendations = self.llm.generate_staffing_recommendations(
            department=department,
            office_capacity=office_capacity,
            overcrowded_days=overcrowded,
            peak_count=peak_count,
        )

        recent_hist = history[-14:]
        return WorkloadForecastResponse(
            department=department,
            available_departments=available_depts,
            office_capacity=office_capacity,
            peak_predicted_count=peak_count,
            overcrowded_days_count=len(overcrowded),
            forecast=[ForecastPointResponse(**pt) for pt in forecast_points],
            recent_history=[
                HistoricalPointResponse(
                    date=h.date,
                    request_count=h.request_count,
                    office_capacity=h.office_capacity,
                    event_type=h.event_type,
                )
                for h in recent_hist
            ],
            staffing_recommendations=recommendations,
        )
