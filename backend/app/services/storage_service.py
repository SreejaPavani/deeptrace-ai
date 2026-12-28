from __future__ import annotations

import shutil
from pathlib import Path

from app.core.config import settings


class LocalStorageService:
    """Safe UUID-keyed local storage service (S3-compatible interface)."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or settings.storage_root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def resolve_safe(self, relative_key: str) -> Path:
        target = (self.root / relative_key).resolve()
        if not str(target).startswith(str(self.root)):
            raise ValueError("Invalid storage key")
        return target

    def save_bytes(self, relative_key: str, data: bytes) -> str:
        target = self.resolve_safe(relative_key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return relative_key.replace("\\", "/")

    def ensure_dir(self, relative_dir: str) -> Path:
        target = self.resolve_safe(relative_dir)
        target.mkdir(parents=True, exist_ok=True)
        return target

    def get_full_path(self, relative_key: str) -> Path:
        return self.resolve_safe(relative_key)

    def delete_path(self, relative_key: str | None) -> None:
        if not relative_key:
            return
        try:
            target = self.resolve_safe(relative_key)
            if target.is_dir():
                shutil.rmtree(target, ignore_errors=True)
            elif target.exists():
                target.unlink()
        except Exception:
            pass


storage_service = LocalStorageService()
