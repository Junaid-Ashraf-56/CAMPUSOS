from pydantic import BaseModel


class GenerateSupportPlanRequest(BaseModel):
    advisor_id: str | None = "user-faculty-01"
