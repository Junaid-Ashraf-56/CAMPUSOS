from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "CampusOS API"
    app_version: str = "1.0.0"
    environment: str = "development"

    database_url: str = (
        "postgresql+psycopg://campusos:campusos_password@localhost:5433/campusos"
    )
    redis_url: str = "redis://localhost:6380/0"

    gemini_api_key: str = ""
    gemini_chat_model: str = "gemini-2.5-flash"
    gemini_embed_model: str = "text-embedding-004"

    frontend_url: str = "http://localhost:3000"
    storage_dir: str = "./storage"

    @property
    def storage_path(self) -> Path:
        path = Path(self.storage_dir).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache
def get_settings() -> Settings:
    return Settings()
