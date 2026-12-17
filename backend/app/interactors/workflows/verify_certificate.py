from sqlalchemy.orm import Session

from app.database.repositories.workflows import WorkflowRepository
from app.schemas.workflows.response import (
    ApprovalStepResponse,
    AuditLogResponse,
    VerifyCertificateResponse,
)
from app.utils.hashing import generate_certificate_hash


class VerifyCertificateInteractor:
    def __init__(self, db: Session):
        self.workflow_repo = WorkflowRepository(db)

    def execute(self, cert_id: str) -> VerifyCertificateResponse:
        cert = self.workflow_repo.get_certificate_by_id(cert_id)
        if cert is None or cert.request is None or cert.request.student is None:
            return VerifyCertificateResponse(
                verified=False,
                status_label="Certificate Not Found",
                certificate_id=cert_id,
                hash_matches=False,
            )

        req = cert.request
        student = req.student
        expected_hash = generate_certificate_hash(
            cert_id=cert.id,
            request_id=req.id,
            student_id=student.id,
            student_name=student.name,
            request_type=req.request_type,
            issued_at=cert.issued_at,
        )
        hash_matches = expected_hash == cert.verification_hash

        return VerifyCertificateResponse(
            verified=hash_matches and req.status == "approved",
            status_label="Verified Authentic" if hash_matches else "Integrity Mismatch",
            certificate_id=cert.id,
            verification_hash=cert.verification_hash,
            hash_matches=hash_matches,
            student_name=student.name,
            student_roll_no=student.student_roll_no,
            department=student.department,
            request_type=req.request_type,
            issued_at=cert.issued_at,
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
        )

    def get_certificate_pdf_path(self, cert_id: str) -> str | None:
        cert = self.workflow_repo.get_certificate_by_id(cert_id)
        return cert.pdf_path if cert else None
