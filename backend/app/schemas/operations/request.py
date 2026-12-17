from pydantic import BaseModel, Field


class ForecastQueryRequest(BaseModel):
    department: str = "Registrar"
    days: int = Field(default=14, ge=3, le=30)
