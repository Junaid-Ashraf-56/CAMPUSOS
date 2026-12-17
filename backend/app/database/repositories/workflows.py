from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.database.models.workflows import ApprovalStep, AuditLog, Certificate, ServiceRequest


class WorkflowRepository:
    def __init__(self, db: Session):
        self.db = db

    def _base_request_query(self):
        return select(ServiceRequest).options(
            joinedload(ServiceRequest.student),
            selectinload(ServiceRequest.approval_steps).joinedload(ApprovalStep.approver),
            selectinload(ServiceRequest.audit_logs).joinedload(AuditLog.actor),
            joinedload(ServiceRequest.certificate),
        )

    def get_request_by_id(self, request_id: str) -> ServiceRequest | None:
        stmt = self._base_request_query().where(ServiceRequest.id == request_id)
        return self.db.scalars(stmt).unique().first()

    def list_requests(
        self,
        student_id: str | None = None,
        department: str | None = None,
        status: str | None = None,
        overdue_only: bool = False,
    ) -> list[ServiceRequest]:
        stmt = self._base_request_query().order_by(ServiceRequest.created_at.desc())
        if student_id:
            stmt = stmt.where(ServiceRequest.student_id == student_id)
        if status:
            stmt = stmt.where(ServiceRequest.status == status)
        if department:
            stmt = stmt.where(ServiceRequest.current_stage == department)
        if overdue_only:
            now = datetime.now(timezone.utc)
            stmt = stmt.where(
                ServiceRequest.status == "pending",
                ServiceRequest.sla_deadline < now,
            )
        return list(self.db.scalars(stmt).unique().all())

    def list_overdue_requests(self, now: datetime | None = None) -> list[ServiceRequest]:
        reference = now or datetime.now(timezone.utc)
        stmt = (
            self._base_request_query()
            .where(ServiceRequest.status == "pending", ServiceRequest.sla_deadline < reference)
            .order_by(ServiceRequest.sla_deadline.asc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def create_request(self, request: ServiceRequest) -> ServiceRequest:
        self.db.add(request)
        self.db.flush()
        return request

    def add_approval_step(self, step: ApprovalStep) -> ApprovalStep:
        self.db.add(step)
        self.db.flush()
        return step

    def add_audit_log(self, log: AuditLog) -> AuditLog:
        self.db.add(log)
        self.db.flush()
        return log

    def create_certificate(self, certificate: Certificate) -> Certificate:
        self.db.add(certificate)
        self.db.flush()
        return certificate

    def get_certificate_by_id(self, cert_id: str) -> Certificate | None:
        stmt = (
            select(Certificate)
            .options(
                joinedload(Certificate.request).joinedload(ServiceRequest.student),
                joinedload(Certificate.request)
                .selectinload(ServiceRequest.approval_steps)
                .joinedload(ApprovalStep.approver),
                joinedload(Certificate.request)
                .selectinload(ServiceRequest.audit_logs)
                .joinedload(AuditLog.actor),
            )
            .where(Certificate.id == cert_id)
        )
        return self.db.scalars(stmt).unique().first()
