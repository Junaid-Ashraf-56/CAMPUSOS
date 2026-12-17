import io
from datetime import datetime
from pathlib import Path

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from app.services.storage import StorageService
from config.settings import get_settings


class PDFGeneratorService:
    """Generates official, cryptographically verifiable university PDF certificates
    with an embedded SHA-256 fingerprint and QR verification code."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.storage = StorageService()

    def generate_certificate_pdf(
        self,
        cert_id: str,
        student_name: str,
        student_roll_no: str,
        department: str,
        request_type: str,
        verification_hash: str,
        issued_at: datetime,
        approver_chain: list[str],
    ) -> str:
        output_path: Path = self.storage.certificate_file_path(cert_id)
        verify_url = f"{self.settings.frontend_url.rstrip('/')}/verify/{cert_id}"

        qr = qrcode.QRCode(version=2, box_size=8, border=2)
        qr.add_data(verify_url)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="#0F172A", back_color="white")
        qr_buffer = io.BytesIO()
        qr_img.save(qr_buffer, format="PNG")
        qr_buffer.seek(0)

        width, height = A4
        c = canvas.Canvas(str(output_path), pagesize=A4)

        # Subtle outer decorative border
        c.setStrokeColor(colors.HexColor("#1E3A8A"))
        c.setLineWidth(3)
        c.rect(14 * mm, 14 * mm, width - 28 * mm, height - 28 * mm)
        c.setStrokeColor(colors.HexColor("#93C5FD"))
        c.setLineWidth(1)
        c.rect(17 * mm, 17 * mm, width - 34 * mm, height - 34 * mm)

        # Header banner
        c.setFillColor(colors.HexColor("#0F172A"))
        c.rect(17 * mm, height - 56 * mm, width - 34 * mm, 39 * mm, fill=1, stroke=0)

        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredString(width / 2, height - 32 * mm, "CAMPUSOS SMART UNIVERSITY")
        c.setFont("Helvetica", 10)
        c.setFillColor(colors.HexColor("#CBD5E1"))
        c.drawCentredString(
            width / 2,
            height - 40 * mm,
            "OFFICE OF THE REGISTRAR  |  DIGITAL VERIFIABLE CREDENTIALS",
        )
        c.setFillColor(colors.HexColor("#34D399"))
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(
            width / 2,
            height - 49 * mm,
            "CRYPTOGRAPHICALLY SIGNED  •  SHA-256 AUTHENTICATED",
        )

        # Title
        title_label = request_type.replace("_", " ").upper()
        c.setFillColor(colors.HexColor("#1E3A8A"))
        c.setFont("Helvetica-Bold", 22)
        c.drawCentredString(width / 2, height - 76 * mm, title_label)

        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(1)
        c.line(45 * mm, height - 82 * mm, width - 45 * mm, height - 82 * mm)

        # Body text
        c.setFillColor(colors.HexColor("#334155"))
        c.setFont("Helvetica", 12)
        c.drawCentredString(width / 2, height - 98 * mm, "This is to officially certify that")

        c.setFillColor(colors.HexColor("#0F172A"))
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredString(width / 2, height - 110 * mm, student_name)

        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica", 11)
        c.drawCentredString(
            width / 2,
            height - 120 * mm,
            f"Roll No: {student_roll_no}   |   Department of {department}",
        )

        c.setFillColor(colors.HexColor("#1E293B"))
        c.setFont("Helvetica", 11.5)
        body_lines = [
            "has fulfilled all institutional fee obligations and maintained an exemplary",
            "disciplinary and academic record during their enrollment at CampusOS Smart University.",
            "This credential has been verified through multi-department digital sign-off",
            "and carries an immutable audit trail recorded on CampusOS.",
        ]
        y = height - 138 * mm
        for line in body_lines:
            c.drawCentredString(width / 2, y, line)
            y -= 7 * mm

        # Approval chain box
        box_y = height - 196 * mm
        c.setFillColor(colors.HexColor("#F8FAFC"))
        c.setStrokeColor(colors.HexColor("#CBD5E1"))
        c.roundRect(26 * mm, box_y, width - 52 * mm, 28 * mm, 4, fill=1, stroke=1)

        c.setFillColor(colors.HexColor("#0F172A"))
        c.setFont("Helvetica-Bold", 10)
        c.drawString(32 * mm, box_y + 20 * mm, "DIGITAL APPROVAL CHAIN")
        c.setFont("Helvetica", 9.5)
        c.setFillColor(colors.HexColor("#334155"))
        chain_text = "  →  ".join(approver_chain) if approver_chain else "Department Coordinator  →  Registrar"
        c.drawString(32 * mm, box_y + 12 * mm, chain_text)
        c.drawString(
            32 * mm,
            box_y + 5 * mm,
            f"Issued On: {issued_at.strftime('%B %d, %Y at %H:%M UTC')}   |   Certificate ID: {cert_id}",
        )

        # QR Code & Verification Footer
        qr_size = 36 * mm
        qr_x = width - 26 * mm - qr_size
        qr_y = 30 * mm
        c.drawImage(ImageReader(qr_buffer), qr_x, qr_y, width=qr_size, height=qr_size)

        c.setFillColor(colors.HexColor("#0F172A"))
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(26 * mm, 58 * mm, "INSTANT PUBLIC VERIFICATION")
        c.setFont("Helvetica", 8.5)
        c.setFillColor(colors.HexColor("#475569"))
        c.drawString(26 * mm, 51 * mm, "Scan the QR code or visit:")
        c.setFillColor(colors.HexColor("#1D4ED8"))
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(26 * mm, 45 * mm, verify_url)

        c.setFillColor(colors.HexColor("#0F172A"))
        c.setFont("Helvetica-Bold", 8)
        c.drawString(26 * mm, 36 * mm, "SHA-256 VERIFICATION FINGERPRINT:")
        c.setFont("Courier", 7.2)
        c.setFillColor(colors.HexColor("#334155"))
        c.drawString(26 * mm, 30 * mm, verification_hash[:48])
        c.drawString(26 * mm, 25 * mm, verification_hash[48:])

        c.showPage()
        c.save()
        return str(output_path)
