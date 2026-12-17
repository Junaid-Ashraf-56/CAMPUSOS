import hashlib
import json
from datetime import datetime


def generate_certificate_hash(
    cert_id: str,
    request_id: str,
    student_id: str,
    student_name: str,
    request_type: str,
    issued_at: datetime,
) -> str:
    payload = {
        "cert_id": cert_id,
        "request_id": request_id,
        "student_id": student_id,
        "student_name": student_name,
        "request_type": request_type,
        "issued_at": issued_at.replace(microsecond=0).isoformat(),
    }
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()
