from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.interactors.workflows.process_approval import ProcessApprovalInteractor
from app.interactors.workflows.submit_request import SubmitRequestInteractor
from app.interactors.workflows.verify_certificate import VerifyCertificateInteractor
from app.schemas.workflows.request import ApprovalDecisionRequest, SubmitServiceRequest
from app.schemas.workflows.response import ServiceRequestResponse, VerifyCertificateResponse

router = APIRouter(prefix="/api/workflows", tags=["Digital Administrative Workflows"])


@router.post("/requests", response_model=ServiceRequestResponse, status_code=201)
def submit_service_request(
    payload: SubmitServiceRequest, db: Session = Depends(get_db)
) -> ServiceRequestResponse:
    return SubmitRequestInteractor(db).execute(payload)


@router.get("/requests", response_model=list[ServiceRequestResponse])
def list_service_requests(
    student_id: str | None = Query(default=None),
    department: str | None = Query(default=None),
    status: str | None = Query(default=None),
    overdue_only: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> list[ServiceRequestResponse]:
    return SubmitRequestInteractor(db).list_requests(
        student_id=student_id,
        department=department,
        status=status,
        overdue_only=overdue_only,
    )


@router.post("/requests/{request_id}/decision", response_model=ServiceRequestResponse)
def decide_service_request(
    request_id: str,
    payload: ApprovalDecisionRequest,
    db: Session = Depends(get_db),
) -> ServiceRequestResponse:
    return ProcessApprovalInteractor(db).execute(request_id=request_id, payload=payload)


@router.get("/verify/{cert_id}", response_model=VerifyCertificateResponse)
def verify_certificate(
    cert_id: str, db: Session = Depends(get_db)
) -> VerifyCertificateResponse:
    return VerifyCertificateInteractor(db).execute(cert_id=cert_id)


@router.get("/certificates/{cert_id}/download")
def download_certificate_pdf(cert_id: str, db: Session = Depends(get_db)) -> FileResponse:
    pdf_path = VerifyCertificateInteractor(db).get_certificate_pdf_path(cert_id=cert_id)
    if not pdf_path or not Path(pdf_path).is_file():
        raise HTTPException(status_code=404, detail="Certificate PDF not found.")
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"CampusOS_Certificate_{cert_id}.pdf",
    )
