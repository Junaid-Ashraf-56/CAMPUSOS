from datetime import datetime

from pydantic import BaseModel


class PolicyCitationResponse(BaseModel):
    chunk_id: str
    doc_title: str
    section: str
    content: str
    relevance_score: float


class AskPolicyResponse(BaseModel):
    question: str
    answer: str
    model_source: str
    citations: list[PolicyCitationResponse]


class OverdueRequestItem(BaseModel):
    request_id: str
    student_name: str
    student_roll_no: str | None = None
    request_type: str
    current_stage: str
    sla_deadline: datetime
    hours_overdue: float
    created_at: datetime


class DepartmentBottleneckStat(BaseModel):
    department: str
    overdue_count: int
    avg_hours_overdue: float


class BottleneckReportResponse(BaseModel):
    generated_at: datetime
    total_overdue: int
    average_hours_overdue: float
    department_breakdown: list[DepartmentBottleneckStat]
    overdue_requests: list[OverdueRequestItem]
    executive_summary: str
    recommendations: list[str]
    model_source: str
