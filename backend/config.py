from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://root:password@127.0.0.1:3306/ai_sentence_learner"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ]
    ai_api_key: str | None = None
    ai_base_url: str = "https://api.example.com/v1"
    ai_model: str = "your-model-name"
    ai_timeout_seconds: float = 20.0
    vector_store_type: str = "faiss"
    embedding_api_key: str | None = None
    embedding_base_url: str = "https://api.example.com/v1"
    embedding_model: str = "your-embedding-model"

    model_config = SettingsConfigDict(
        env_file=(PROJECT_DIR / ".env", BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
