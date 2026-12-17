from collections import defaultdict

from sqlalchemy.orm import Session

from app.database.repositories.workflows import WorkflowRepository
from app.schemas.intelligence.response import (
    BottleneckReportResponse,
    DepartmentBottleneckStat,
    OverdueRequestItem,
)
from app.services.llm import LLMService
from app.utils.datetime import hours_overdue, utc_now


class GenerateBottleneckReportInteractor:
    def __init__(self, db: Session):
        self.workflow_repo = WorkflowRepository(db)
        self.llm = LLMService()

    def execute(self) -> BottleneckReportResponse:
        now = utc_now()
        overdue_reqs = self.workflow_repo.list_overdue_requests(now=now)

        dept_hours: dict[str, list[float]] = defaultdict(list)
        overdue_items: list[OverdueRequestItem] = []

        for req in overdue_reqs:
            hrs = hours_overdue(req.sla_deadline, now)
            dept_hours[req.current_stage].append(hrs)
            overdue_items.append(
                OverdueRequestItem(
                    request_id=req.id,
                    student_name=req.student.name if req.student else "Unknown",
                    student_roll_no=req.student.student_roll_no if req.student else None,
                    request_type=req.request_type,
                    current_stage=req.current_stage,
                    sla_deadline=req.sla_deadline,
                    hours_overdue=hrs,
                    created_at=req.created_at,
                )
            )

        breakdown = [
            DepartmentBottleneckStat(
                department=dept,
                overdue_count=len(hrs_list),
                avg_hours_overdue=round(sum(hrs_list) / len(hrs_list), 1),
            )
            for dept, hrs_list in sorted(
                dept_hours.items(), key=lambda kv: len(kv[1]), reverse=True
            )
        ]

        dept_counts = {stat.department: stat.overdue_count for stat in breakdown}
        ai_report = self.llm.generate_bottleneck_report(
            overdue_items=[item.model_dump() for item in overdue_items],
            dept_counts=dept_counts,
        )

        avg_overdue = (
            round(sum(i.hours_overdue for i in overdue_items) / len(overdue_items), 1)
            if overdue_items
            else 0.0
        )

        return BottleneckReportResponse(
            generated_at=now,
            total_overdue=len(overdue_items),
            average_hours_overdue=avg_overdue,
            department_breakdown=breakdown,
            overdue_requests=overdue_items,
            executive_summary=ai_report["executive_summary"],
            recommendations=ai_report["recommendations"],
            model_source=ai_report["model_source"],
        )
