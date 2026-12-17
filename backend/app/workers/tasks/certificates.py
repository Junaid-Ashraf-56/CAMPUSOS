from datetime import datetime

from app.services.pdf_generator import PDFGeneratorService
from app.workers.celery import celery_app


@celery_app.task(name="campusos.generate_certificate_pdf")
def generate_certificate_pdf_task(
    cert_id: str,
    student_name: str,
    student_roll_no: str,
    department: str,
    request_type: str,
    verification_hash: str,
    issued_at_iso: str,
    approver_chain: list[str],
) -> str:
    service = PDFGeneratorService()
    return service.generate_certificate_pdf(
        cert_id=cert_id,
        student_name=student_name,
        student_roll_no=student_roll_no,
        department=department,
        request_type=request_type,
        verification_hash=verification_hash,
        issued_at=datetime.fromisoformat(issued_at_iso),
        approver_chain=approver_chain,
    )
