import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 统一使用正斜杠路径，避免 Windows 反斜杠 + 空格/中文导致 SQLite URL 解析失败
_DATA_DIR = (BASE_DIR / "data").as_posix()


class Settings(BaseSettings):
    APP_NAME: str = "简历RMS专家-猎头版"
    VERSION: str = "1.0.0"
    DEBUG: bool = True

    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # SQLite 异步 URL：sqlite+aiosqlite:/// + 绝对路径(正斜杠)
    DATABASE_URL: str = f"sqlite+aiosqlite:///{_DATA_DIR}/rms.db"
    CHROMA_DB_PATH: str = f"{_DATA_DIR}/chroma_db"
    UPLOAD_DIR: str = f"{_DATA_DIR}/uploads"
    EXPORT_DIR: str = f"{_DATA_DIR}/exports"

    EMBEDDING_MODEL: str = "moka-ai/m3e-base"
    EMBEDDING_DEVICE: str = "cpu"
    EMBEDDING_BATCH_SIZE: int = 32

    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

for dir_path in [settings.UPLOAD_DIR, settings.EXPORT_DIR, settings.CHROMA_DB_PATH]:
    os.makedirs(dir_path, exist_ok=True)
