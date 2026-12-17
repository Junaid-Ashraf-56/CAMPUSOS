from pathlib import Path

from config.settings import get_settings


class StorageService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.base_dir = self.settings.storage_path
        self.certs_dir = self.base_dir / "certificates"
        self.reports_dir = self.base_dir / "reports"
        self.certs_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def certificate_file_path(self, cert_id: str) -> Path:
        return self.certs_dir / f"certificate_{cert_id}.pdf"

    def report_file_path(self, report_id: str) -> Path:
        return self.reports_dir / f"bottleneck_report_{report_id}.json"

    def exists(self, path_str: str) -> bool:
        return Path(path_str).is_file()
