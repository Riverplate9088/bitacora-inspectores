import os
from pathlib import Path


class Config:
  BASE_DIR = Path(__file__).resolve().parent.parent
  DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
  DATABASE_PATH = Path(os.getenv("DATABASE_PATH", DATA_DIR / "bitacora.db"))
  UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", DATA_DIR / "uploads"))
  EXPORT_DIR = Path(os.getenv("EXPORT_DIR", DATA_DIR / "exports"))
  SECRET_KEY = os.getenv("SECRET_KEY", "bitacora-offline-dev-key")
  MAX_CONTENT_LENGTH = 16 * 1024 * 1024
  ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
