from datetime import date

from pydantic import BaseModel


class ForecastPointResponse(BaseModel):
    date: date
    predicted_count: int
    office_capacity: int
    utilization_pct: float
    is_overcrowded: bool
    event_hint: str


class HistoricalPointResponse(BaseModel):
    date: date
    request_count: int
    office_capacity: int
    event_type: str


class WorkloadForecastResponse(BaseModel):
    department: str
    available_departments: list[str]
    office_capacity: int
    peak_predicted_count: int
    overcrowded_days_count: int
    forecast: list[ForecastPointResponse]
    recent_history: list[HistoricalPointResponse]
    staffing_recommendations: list[str]
