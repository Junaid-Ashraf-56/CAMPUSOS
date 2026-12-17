import json
from datetime import datetime, timezone

from app.services.storage import StorageService
from app.workers.celery import celery_app


@celery_app.task(name="campusos.export_bottleneck_report")
def export_bottleneck_report_task(report_id: str, report_payload: dict) -> str:
    storage = StorageService()
    path = storage.report_file_path(report_id)
    payload = {
        "report_id": report_id,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        **report_payload,
    }
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return str(path)
