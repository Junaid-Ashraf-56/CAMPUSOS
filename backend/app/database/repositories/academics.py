from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database.models.academics import AcademicRecord, SupportPlan


class AcademicRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_all_records(self, risk_level: str | None = None) -> list[AcademicRecord]:
        stmt = (
            select(AcademicRecord)
            .options(joinedload(AcademicRecord.student))
            .order_by(AcademicRecord.gpa.asc(), AcademicRecord.attendance_rate.asc())
        )
        if risk_level:
            stmt = stmt.where(AcademicRecord.risk_level == risk_level)
        return list(self.db.scalars(stmt).all())

    def get_latest_record_for_student(self, student_id: str) -> AcademicRecord | None:
        stmt = (
            select(AcademicRecord)
            .options(joinedload(AcademicRecord.student))
            .where(AcademicRecord.student_id == student_id)
            .order_by(AcademicRecord.updated_at.desc())
        )
        return self.db.scalars(stmt).first()

    def create_record(self, record: AcademicRecord) -> AcademicRecord:
        self.db.add(record)
        self.db.flush()
        return record

    def create_support_plan(self, plan: SupportPlan) -> SupportPlan:
        self.db.add(plan)
        self.db.flush()
        return plan

    def list_support_plans(self, student_id: str) -> list[SupportPlan]:
        stmt = (
            select(SupportPlan)
            .options(joinedload(SupportPlan.student), joinedload(SupportPlan.advisor))
            .where(SupportPlan.student_id == student_id)
            .order_by(SupportPlan.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())
