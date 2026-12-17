from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.models.workflows import ApprovalStep, AuditLog, ServiceRequest
from app.database.repositories.users import UserRepository
from app.database.repositories.workflows import WorkflowRepository
from app.schemas.workflows.request import SubmitServiceRequest
from app.schemas.workflows.response import (
    ApprovalStepResponse,
    AuditLogResponse,
    CertificateSummaryResponse,
    ServiceRequestResponse,
)
from app.utils.datetime import compute_sla_deadline, hours_overdue, utc_now
from config.settings import get_settings


def serialize_service_request(req: ServiceRequest) -> ServiceRequestResponse:
    settings = get_settings()
    now = utc_now()
    overdue_hrs = hours_overdue(req.sla_deadline, now) if req.status == "pending" else 0.0
    is_overdue = req.status == "pending" and overdue_hrs > 0

    cert_summary = None
    if req.certificate is not None:
        cert_summary = CertificateSummaryResponse(
            id=req.certificate.id,
            verification_hash=req.certificate.verification_hash,
            issued_at=req.certificate.issued_at,
            download_url=f"/api/workflows/certificates/{req.certificate.id}/download",
            verify_url=f"{settings.frontend_url.rstrip('/')}/verify/{req.certificate.id}",
        )

    return ServiceRequestResponse(
        id=req.id,
        student_id=req.student_id,
        student_name=req.student.name if req.student else "Unknown Student",
        student_roll_no=req.student.student_roll_no if req.student else None,
        student_department=req.student.department if req.student else "General",
        fee_cleared=req.student.fee_cleared if req.student else False,
        disciplinary_clear=req.student.disciplinary_clear if req.student else False,
        request_type=req.request_type,
        purpose=req.purpose,
        status=req.status,
        current_stage=req.current_stage,
        sla_deadline=req.sla_deadline,
        is_overdue=is_overdue,
        hours_overdue=overdue_hrs,
        created_at=req.created_at,
        approval_steps=[
            ApprovalStepResponse(
                id=step.id,
                step_order=step.step_order,
                department=step.department,
                approver_id=step.approver_id,
                approver_name=step.approver.name if step.approver else None,
                status=step.status,
                remarks=step.remarks,
                decided_at=step.decided_at,
            )
            for step in sorted(req.approval_steps, key=lambda s: s.step_order)
        ],
        audit_logs=[
            AuditLogResponse(
                id=log.id,
                actor_id=log.actor_id,
                actor_name=log.actor.name if log.actor else "CampusOS System",
                action=log.action,
                metadata_json=log.metadata_json,
                timestamp=log.timestamp,
            )
            for log in sorted(req.audit_logs, key=lambda l: l.timestamp)
        ],
        certificate=cert_summary,
    )


class SubmitRequestInteractor:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.workflow_repo = WorkflowRepository(db)

    def execute(self, payload: SubmitServiceRequest) -> ServiceRequestResponse:
        student = self.user_repo.get_by_id(payload.student_id)
        if student is None:
            raise HTTPException(status_code=404, detail="Student record not found.")

        if payload.request_type in ("character_certificate", "transcript"):
            failed_checks = []
            if not student.fee_cleared:
                failed_checks.append("Tuition Fee Clearance hold detected")
            if not student.disciplinary_clear:
                failed_checks.append("Disciplinary Clearance hold detected")
            if failed_checks:
                raise HTTPException(
                    status_code=422,
                    detail="Automated eligibility verification failed: " + "; ".join(failed_checks),
                )

        now = utc_now()
        service_request = ServiceRequest(
            student_id=student.id,
            request_type=payload.request_type,
            purpose=payload.purpose,
            status="pending",
            current_stage="Department Coordinator",
            sla_deadline=compute_sla_deadline(hours=48, from_time=now),
            created_at=now,
            updated_at=now,
        )
        self.workflow_repo.create_request(service_request)

        # Two-stage approval pipeline: Department Coordinator -> Registrar
        self.workflow_repo.add_approval_step(
            ApprovalStep(
                request_id=service_request.id,
                step_order=1,
                department="Department Coordinator",
                status="pending",
            )
        )
        self.workflow_repo.add_approval_step(
            ApprovalStep(
                request_id=service_request.id,
                step_order=2,
                department="Registrar",
                status="pending",
            )
        )

        self.workflow_repo.add_audit_log(
            AuditLog(
                request_id=service_request.id,
                actor_id=student.id,
                action="REQUEST_SUBMITTED",
                metadata_json={
                    "request_type": payload.request_type,
                    "eligibility_passed": True,
                    "fee_cleared": student.fee_cleared,
                    "disciplinary_clear": student.disciplinary_clear,
                },
                timestamp=now,
            )
        )

        self.db.commit()
        self.db.expire_all()
        hydrated = self.workflow_repo.get_request_by_id(service_request.id)
        assert hydrated is not None
        return serialize_service_request(hydrated)

    def list_requests(
        self,
        student_id: str | None = None,
        department: str | None = None,
        status: str | None = None,
        overdue_only: bool = False,
    ) -> list[ServiceRequestResponse]:
        items = self.workflow_repo.list_requests(
            student_id=student_id,
            department=department,
            status=status,
            overdue_only=overdue_only,
        )
        return [serialize_service_request(item) for item in items]
