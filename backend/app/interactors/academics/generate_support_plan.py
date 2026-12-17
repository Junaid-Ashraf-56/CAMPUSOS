from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.models.academics import SupportPlan
from app.database.repositories.academics import AcademicRepository
from app.schemas.academics.response import SupportPlanResponse
from app.services.llm import LLMService


class GenerateSupportPlanInteractor:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AcademicRepository(db)
        self.llm = LLMService()

    def execute(self, student_id: str, advisor_id: str | None = None) -> SupportPlanResponse:
        record = self.repo.get_latest_record_for_student(student_id)
        if record is None or record.student is None:
            raise HTTPException(status_code=404, detail="Academic record for student not found.")

        student = record.student
        generated = self.llm.generate_support_plan(
            student_name=student.name,
            department=student.department,
            semester=record.semester,
            gpa=record.gpa,
            attendance_rate=record.attendance_rate,
            risk_level=record.risk_level,
        )

        plan = SupportPlan(
            student_id=student.id,
            advisor_id=advisor_id,
            summary=generated["summary"],
            action_items=generated["action_items"],
            recommended_resources=generated["recommended_resources"],
        )
        self.repo.create_support_plan(plan)
        self.db.commit()

        return SupportPlanResponse(
            id=plan.id,
            student_id=student.id,
            student_name=student.name,
            department=student.department,
            gpa=record.gpa,
            attendance_rate=record.attendance_rate,
            risk_level=record.risk_level,
            summary=plan.summary,
            action_items=plan.action_items,
            recommended_resources=plan.recommended_resources,
            created_at=plan.created_at,
        )
