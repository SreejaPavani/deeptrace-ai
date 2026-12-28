from __future__ import annotations

import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(REPO_ROOT / ".env"), extra="ignore")

    APP_NAME: str = "DeepTrace AI"
    APP_ENV: str = "development"
    AUTO_SEED_DEMO: bool = False
    APP_SECRET_KEY: str = "deeptrace-dev-secret-key-change-in-production-9f8e7d6c5b4a"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 180
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    DATABASE_URL: str = f"sqlite:///{(BACKEND_ROOT / 'data' / 'deeptrace.db').as_posix()}"
    STORAGE_BACKEND: str = "local"
    LOCAL_STORAGE_DIR: str = str(BACKEND_ROOT / "data" / "storage")

    USE_CELERY: bool = False
    REDIS_URL: str = "redis://localhost:6379/0"

    MAX_IMAGE_SIZE_MB: int = 25
    MAX_VIDEO_SIZE_MB: int = 250
    DEFAULT_RETENTION_DAYS: int = 30

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000,http://localhost:4173"

    ML_DEVICE: str = "auto"
    ML_WEIGHTS_DIR: str = str(REPO_ROOT / "ml" / "weights")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def storage_root(self) -> Path:
        p = Path(self.LOCAL_STORAGE_DIR)
        if not p.is_absolute():
            p = (BACKEND_ROOT / p).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p


settings = Settings()
os.makedirs(BACKEND_ROOT / "data", exist_ok=True)
