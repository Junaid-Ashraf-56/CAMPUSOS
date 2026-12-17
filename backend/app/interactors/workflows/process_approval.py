import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database.models.workflows import AuditLog, Certificate
from app.database.repositories.users import UserRepository
from app.database.repositories.workflows import WorkflowRepository
from app.interactors.workflows.submit_request import serialize_service_request
from app.schemas.workflows.request import ApprovalDecisionRequest
from app.schemas.workflows.response import ServiceRequestResponse
from app.services.pdf_generator import PDFGeneratorService
from app.utils.datetime import utc_now
from app.utils.hashing import generate_certificate_hash


class ProcessApprovalInteractor:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.workflow_repo = WorkflowRepository(db)
        self.pdf_service = PDFGeneratorService()

    def execute(
        self, request_id: str, payload: ApprovalDecisionRequest
    ) -> ServiceRequestResponse:
        req = self.workflow_repo.get_request_by_id(request_id)
        if req is None:
            raise HTTPException(status_code=404, detail="Service request not found.")
        if req.status != "pending":
            raise HTTPException(
                status_code=400, detail=f"Request is already finalized with status '{req.status}'."
            )

        approver = self.user_repo.get_by_id(payload.approver_id)
        if approver is None:
            raise HTTPException(status_code=404, detail="Approver user not found.")

        steps = sorted(req.approval_steps, key=lambda s: s.step_order)
        current_step = next((s for s in steps if s.status == "pending"), None)
        if current_step is None:
            raise HTTPException(status_code=400, detail="No pending approval stage remains.")

        now = utc_now()
        current_step.status = payload.decision
        current_step.approver_id = approver.id
        current_step.remarks = payload.remarks or (
            "Approved via CampusOS Digital Queue."
            if payload.decision == "approved"
            else "Rejected during departmental review."
        )
        current_step.decided_at = now
        req.updated_at = now

        if payload.decision == "rejected":
            req.status = "rejected"
            req.current_stage = f"Rejected at {current_step.department}"
            self.workflow_repo.add_audit_log(
                AuditLog(
                    request_id=req.id,
                    actor_id=approver.id,
                    action="STAGE_REJECTED",
                    metadata_json={
                        "stage": current_step.department,
                        "remarks": current_step.remarks,
                    },
                    timestamp=now,
                )
            )
        else:
            next_step = next((s for s in steps if s.status == "pending"), None)
            if next_step is not None:
                req.current_stage = next_step.department
                self.workflow_repo.add_audit_log(
                    AuditLog(
                        request_id=req.id,
                        actor_id=approver.id,
                        action="STAGE_APPROVED",
                        metadata_json={
                            "stage": current_step.department,
                            "next_stage": next_step.department,
                            "remarks": current_step.remarks,
                        },
                        timestamp=now,
                    )
                )
            else:
                req.status = "approved"
                req.current_stage = "Completed"
                cert_id = f"cert-{uuid.uuid4().hex[:10]}"
                student = req.student
                verification_hash = generate_certificate_hash(
                    cert_id=cert_id,
                    request_id=req.id,
                    student_id=student.id,
                    student_name=student.name,
                    request_type=req.request_type,
                    issued_at=now,
                )

                approver_chain = []
                for st in steps:
                    name = (
                        approver.name
                        if st.id == current_step.id
                        else (st.approver.name if st.approver else "Authorized Officer")
                    )
                    approver_chain.append(f"{st.department} ({name})")

                pdf_path = self.pdf_service.generate_certificate_pdf(
                    cert_id=cert_id,
                    student_name=student.name,
                    student_roll_no=student.student_roll_no or "N/A",
                    department=student.department,
                    request_type=req.request_type,
                    verification_hash=verification_hash,
                    issued_at=now,
                    approver_chain=approver_chain,
                )
                self.workflow_repo.create_certificate(
                    Certificate(
                        id=cert_id,
                        request_id=req.id,
                        verification_hash=verification_hash,
                        pdf_path=pdf_path,
                        issued_at=now,
                    )
                )
                self.workflow_repo.add_audit_log(
                    AuditLog(
                        request_id=req.id,
                        actor_id=approver.id,
                        action="CERTIFICATE_ISSUED",
                        metadata_json={
                            "stage": current_step.department,
                            "certificate_id": cert_id,
                            "verification_hash": verification_hash,
                            "remarks": current_step.remarks,
                        },
                        timestamp=now,
                    )
                )

        self.db.commit()
        self.db.expire_all()
        hydrated = self.workflow_repo.get_request_by_id(req.id)
        assert hydrated is not None
        return serialize_service_request(hydrated)
