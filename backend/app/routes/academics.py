from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.interactors.academics.generate_support_plan import GenerateSupportPlanInteractor
from app.interactors.academics.get_at_risk_students import GetAtRiskStudentsInteractor
from app.schemas.academics.request import GenerateSupportPlanRequest
from app.schemas.academics.response import FacultyAnalyticsResponse, SupportPlanResponse

router = APIRouter(prefix="/api/academics", tags=["Smart Academic Analytics"])


@router.get("/at-risk", response_model=FacultyAnalyticsResponse)
def get_at_risk_students(
    risk_level: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> FacultyAnalyticsResponse:
    return GetAtRiskStudentsInteractor(db).execute(risk_level=risk_level)


@router.post("/support-plan/{student_id}", response_model=SupportPlanResponse)
def generate_support_plan(
    student_id: str,
    payload: GenerateSupportPlanRequest | None = Body(default=None),
    db: Session = Depends(get_db),
) -> SupportPlanResponse:
    advisor_id = payload.advisor_id if payload else "user-faculty-01"
    return GenerateSupportPlanInteractor(db).execute(
        student_id=student_id, advisor_id=advisor_id
    )
