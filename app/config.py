import os
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


class Settings:

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    GROQ_MODEL = os.getenv("GROQ_MODEL")

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))

    CHUNK_OVERLAP = int(
        os.getenv("CHUNK_OVERLAP", "150")
    )

    TOP_K = int(os.getenv("TOP_K", "5"))

    MAX_PDF_SIZE_MB = int(
        os.getenv("MAX_PDF_SIZE_MB", "10")
    )

    MAX_HISTORY_TURNS = int(
        os.getenv("MAX_HISTORY_TURNS", "10")
    )

    CHROMA_DB_PATH = BASE_DIR / "chroma_db"

    UPLOAD_DIR = BASE_DIR / "uploads"

    LLM_TIMEOUT_SECONDS = int(
        os.getenv("LLM_TIMEOUT_SECONDS", "20")
    )

    LLM_TOTAL_TIMEOUT_SECONDS = int(
        os.getenv("LLM_TOTAL_TIMEOUT_SECONDS", "60")
    )

    LLM_MAX_ATTEMPTS = int(
        os.getenv("LLM_MAX_ATTEMPTS", "3")
    )

    LLM_MAX_CONCURRENT_REQUESTS = int(
        os.getenv("LLM_MAX_CONCURRENT_REQUESTS", "5")
    )

    MAX_CONCURRENT_UPLOADS = int(
        os.getenv("MAX_CONCURRENT_UPLOADS", "1")
    )

    MAX_ACTIVE_SESSIONS = int(
        os.getenv("MAX_ACTIVE_SESSIONS", "50")
    )


settings = Settings()


if not settings.GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing")

if not settings.GROQ_MODEL:
    raise ValueError("GROQ_MODEL is missing")

if settings.CHUNK_SIZE <= 0:
    raise ValueError("CHUNK_SIZE must be positive")

if not 0 <= settings.CHUNK_OVERLAP < settings.CHUNK_SIZE:
    raise ValueError("Invalid CHUNK_OVERLAP")

if settings.TOP_K <= 0:
    raise ValueError("TOP_K must be positive")

if settings.MAX_PDF_SIZE_MB <= 0:
    raise ValueError("MAX_PDF_SIZE_MB must be positive")

if settings.MAX_HISTORY_TURNS <= 0:
    raise ValueError("MAX_HISTORY_TURNS must be positive")


for setting_name in (
    "LLM_TIMEOUT_SECONDS",
    "LLM_TOTAL_TIMEOUT_SECONDS",
    "LLM_MAX_ATTEMPTS",
    "LLM_MAX_CONCURRENT_REQUESTS",
    "MAX_CONCURRENT_UPLOADS",
    "MAX_ACTIVE_SESSIONS"
):
    if getattr(settings, setting_name) <= 0:
        raise ValueError(
            f"{setting_name} must be positive."
        )