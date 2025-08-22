import os
from pathlib import Path

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SERVICE_BASE_URL: AnyHttpUrl | None = None

    DATABASE_URL: str = Field(...)
    REDIS_URL: str = "redis://redis:6379/0"
    MEDIA_ROOT: str = "/data/media"

    UPLOAD_MAX_BYTES: int = 1_073_741_824  # 1 GB
    UPLOAD_RATE_LIMIT: int = 5
    UPLOAD_WINDOW_SEC: int = 60
    CONVERT_MAX_CONCURRENCY: int = 2

    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", ".env.docker"), extra="ignore"
    )


settings = Settings()


def ensure_media_root() -> None:
    Path(settings.MEDIA_ROOT).mkdir(parents=True, exist_ok=True)


def ensure_media_root() -> None:
    Path(settings.MEDIA_ROOT).mkdir(parents=True, exist_ok=True)
