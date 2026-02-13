import os
from dotenv import load_dotenv

load_dotenv()


def _as_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "AI Document & Multimedia Q&A")
    APP_ENV: str = os.getenv("APP_ENV", "dev")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://admin:admin@postgres:5432/aidoc")

    QDRANT_URL: str = os.getenv("QDRANT_URL", "")
    QDRANT_API_KEY: str | None = os.getenv("QDRANT_API_KEY")
    QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION", "document_chunks")
    VECTOR_SIZE: int = _as_int("VECTOR_SIZE", 384)

    MISTRAL_API_KEY: str | None = os.getenv("MISTRAL_API_KEY")
    MISTRAL_MODEL: str = os.getenv("MISTRAL_MODEL", "mistral-small-latest")
    LLM_MAX_TOKENS: int = _as_int("LLM_MAX_TOKENS", 4700)
    SUMMARY_MAX_TOKENS: int = _as_int("SUMMARY_MAX_TOKENS", 1000)

    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379")

    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    WHISPER_MODEL: str = os.getenv("WHISPER_MODEL", "base")


settings = Settings()
