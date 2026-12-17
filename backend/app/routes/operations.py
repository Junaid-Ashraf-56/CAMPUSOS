from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.interactors.operations.forecast_workload import ForecastWorkloadInteractor
from app.schemas.operations.response import WorkloadForecastResponse

router = APIRouter(prefix="/api/operations", tags=["Predictive Campus Operations"])


@router.get("/forecast", response_model=WorkloadForecastResponse)
def get_workload_forecast(
    department: str = Query(default="Registrar"),
    days: int = Query(default=14, ge=3, le=30),
    db: Session = Depends(get_db),
) -> WorkloadForecastResponse:
    return ForecastWorkloadInteractor(db).execute(department=department, days=days)
