from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    APP_NAME: str = "Van Check"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"

    DATABASE_URL: str = "sqlite:///data/db/van_check.db"

    STORAGE_BACKEND: str = "local"
    UPLOAD_DIR: str = "data/uploads"
    ANNOTATED_DIR: str = "data/annotated"
    REPORTS_DIR: str = "data/reports"

    S3_BUCKET: str = ""
    S3_REGION: str = ""
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""

    MODEL_PATH: str = "model/yolov8_damage.pt"
    CONFIDENCE_THRESHOLD: float = 0.25
    IOU_THRESHOLD: float = 0.3

    HOST: str = "127.0.0.1"
    PORT: int = 8001

    @property
    def BASE_DIR(self) -> Path:
        return Path(__file__).resolve().parent.parent


settings = Settings()
