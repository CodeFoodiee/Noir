import os

from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


# Application environment
APP_ENV = os.getenv(
    "APP_ENV",
    "development"
).strip().lower()


if APP_ENV not in {"development", "production"}:
    raise RuntimeError("Invalid APP_ENV configuration.")


# Development frontend origins
DEVELOPMENT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


# Configurable CORS origins
configured_origins = os.getenv("CORS_ORIGINS", "")

CORS_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in configured_origins.split(",")
    if origin.strip()
]


if APP_ENV == "development" and not CORS_ORIGINS:
    CORS_ORIGINS = DEVELOPMENT_ORIGINS.copy()


# Production configuration validation
if APP_ENV == "production":

    if not CORS_ORIGINS:
        raise RuntimeError(
            "CORS_ORIGINS must be configured in production."
        )

    if not os.getenv("TMDB_ACCESS_TOKEN", "").strip():
        raise RuntimeError(
            "TMDB_ACCESS_TOKEN must be configured in production."
        )


if "*" in CORS_ORIGINS:
    raise RuntimeError(
        "Wildcard CORS origins are not permitted."
    )