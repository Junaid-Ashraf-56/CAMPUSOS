from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.interactors.intelligence.ask_policy_assistant import AskPolicyAssistantInteractor
from app.interactors.intelligence.generate_bottleneck_report import (
    GenerateBottleneckReportInteractor,
)
from app.schemas.intelligence.request import AskPolicyRequest
from app.schemas.intelligence.response import AskPolicyResponse, BottleneckReportResponse

router = APIRouter(prefix="/api/intelligence", tags=["GenAI Assistant & Management Intelligence"])


@router.post("/ask", response_model=AskPolicyResponse)
def ask_policy_assistant(
    payload: AskPolicyRequest, db: Session = Depends(get_db)
) -> AskPolicyResponse:
    return AskPolicyAssistantInteractor(db).execute(payload=payload)


@router.get("/bottlenecks", response_model=BottleneckReportResponse)
def get_bottlenecks(db: Session = Depends(get_db)) -> BottleneckReportResponse:
    return GenerateBottleneckReportInteractor(db).execute()
