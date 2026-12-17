from datetime import datetime

from pydantic import BaseModel


class StudentAcademicItem(BaseModel):
    record_id: str
    student_id: str
    student_name: str
    student_roll_no: str | None = None
    department: str
    semester: str
    gpa: float
    attendance_rate: float
    credits_completed: int
    risk_level: str
    risk_reasons: list[str]
    has_support_plan: bool


class FacultyAnalyticsResponse(BaseModel):
    total_students: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    average_gpa: float
    average_attendance: float
    students: list[StudentAcademicItem]


class SupportPlanResponse(BaseModel):
    id: str
    student_id: str
    student_name: str
    department: str
    gpa: float
    attendance_rate: float
    risk_level: str
    summary: str
    action_items: list[str]
    recommended_resources: list[str]
    created_at: datetime
