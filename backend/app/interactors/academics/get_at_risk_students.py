from sqlalchemy.orm import Session

from app.database.repositories.academics import AcademicRepository
from app.schemas.academics.response import FacultyAnalyticsResponse, StudentAcademicItem


class GetAtRiskStudentsInteractor:
    def __init__(self, db: Session):
        self.repo = AcademicRepository(db)

    def execute(self, risk_level: str | None = None) -> FacultyAnalyticsResponse:
        all_records = self.repo.list_all_records()

        items: list[StudentAcademicItem] = []
        high_cnt = medium_cnt = low_cnt = 0

        for rec in all_records:
            reasons: list[str] = []
            if rec.attendance_rate < 75.0:
                reasons.append(f"Attendance {rec.attendance_rate:.1f}% (< 75% threshold)")
            if rec.gpa < 2.5:
                reasons.append(f"GPA {rec.gpa:.2f} (< 2.50 standing)")

            # Dynamic risk classification matching university policy
            if rec.attendance_rate < 70.0 or rec.gpa < 2.2:
                computed_risk = "high"
                high_cnt += 1
            elif rec.attendance_rate < 75.0 or rec.gpa < 2.5 or rec.risk_level == "medium":
                computed_risk = "medium"
                medium_cnt += 1
            else:
                computed_risk = "low"
                low_cnt += 1

            if risk_level and computed_risk != risk_level:
                continue

            existing_plans = self.repo.list_support_plans(rec.student_id)
            items.append(
                StudentAcademicItem(
                    record_id=rec.id,
                    student_id=rec.student_id,
                    student_name=rec.student.name if rec.student else "Unknown",
                    student_roll_no=rec.student.student_roll_no if rec.student else None,
                    department=rec.student.department if rec.student else "General",
                    semester=rec.semester,
                    gpa=rec.gpa,
                    attendance_rate=rec.attendance_rate,
                    credits_completed=rec.credits_completed,
                    risk_level=computed_risk,
                    risk_reasons=reasons or ["In good academic standing"],
                    has_support_plan=len(existing_plans) > 0,
                )
            )

        risk_order = {"high": 0, "medium": 1, "low": 2}
        items.sort(key=lambda x: (risk_order.get(x.risk_level, 3), x.gpa, x.attendance_rate))

        total = len(all_records)
        avg_gpa = round(sum(r.gpa for r in all_records) / total, 2) if total else 0.0
        avg_att = round(sum(r.attendance_rate for r in all_records) / total, 1) if total else 0.0

        return FacultyAnalyticsResponse(
            total_students=total,
            high_risk_count=high_cnt,
            medium_risk_count=medium_cnt,
            low_risk_count=low_cnt,
            average_gpa=avg_gpa,
            average_attendance=avg_att,
            students=items,
        )
