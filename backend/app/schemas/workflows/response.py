from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class EligibilityCheckResponse(BaseModel):
    fee_cleared: bool
    disciplinary_clear: bool
    eligible: bool
    message: str


class ApprovalStepResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    step_order: int
    department: str
    approver_id: str | None = None
    approver_name: str | None = None
    status: str
    remarks: str | None = None
    decided_at: datetime | None = None


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    actor_id: str | None = None
    actor_name: str | None = None
    action: str
    metadata_json: dict[str, Any]
    timestamp: datetime


class CertificateSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    verification_hash: str
    issued_at: datetime
    download_url: str
    verify_url: str


class ServiceRequestResponse(BaseModel):
    id: str
    student_id: str
    student_name: str
    student_roll_no: str | None = None
    student_department: str
    fee_cleared: bool
    disciplinary_clear: bool
    request_type: str
    purpose: str
    status: str
    current_stage: str
    sla_deadline: datetime
    is_overdue: bool
    hours_overdue: float
    created_at: datetime
    approval_steps: list[ApprovalStepResponse]
    audit_logs: list[AuditLogResponse]
    certificate: CertificateSummaryResponse | None = None


class VerifyCertificateResponse(BaseModel):
    verified: bool
    status_label: str
    certificate_id: str
    verification_hash: str | None = None
    hash_matches: bool = False
    student_name: str | None = None
    student_roll_no: str | None = None
    department: str | None = None
    request_type: str | None = None
    issued_at: datetime | None = None
    approval_steps: list[ApprovalStepResponse] = []
    audit_logs: list[AuditLogResponse] = []
