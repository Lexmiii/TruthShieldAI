"""
backend/app/core/config.py

This file is the single source of truth for all configuration.
Instead of hardcoding values like port numbers or file paths
throughout the codebase, everything reads from here.

Pydantic Settings automatically reads from your .env file —
so changing a value in .env instantly changes it everywhere.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path


class Settings(BaseSettings):
    """
    Every field here maps to a variable in your .env file.
    The Field(default=...) value is what gets used if the
    .env variable isn't set — a safe fallback.
    """

    # ── APP INFO ──────────────────────────────────────────
    app_name: str = "TruthShield AI"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False)

    # ── SERVER ────────────────────────────────────────────
    backend_host: str = Field(default="localhost")
    backend_port: int = Field(default=8000)

    # ── DATABASE ──────────────────────────────────────────
    database_url: str = Field(default="sqlite+aiosqlite:///./truthshield.db")

    # ── FILE STORAGE ──────────────────────────────────────
    # Path() lets us work with file paths in a cross-platform way
    # (works on Windows, Mac, and Linux without changing the code)
    upload_dir: Path = Field(default=Path("./uploads"))
    reports_dir: Path = Field(default=Path("./reports"))
    max_upload_size_mb: int = Field(default=500)

    # ── ML CONFIGURATION ──────────────────────────────────
    device: str = Field(default="cpu")
    whisper_model: str = Field(default="base")

    # ── CORS ──────────────────────────────────────────────
    # List of origins (URLs) that are allowed to call our API
    # We'll expand this with the production URL in Phase 10
    allowed_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    class Config:
        # Tell Pydantic where to find the .env file
        env_file = ".env"
        env_file_encoding = "utf-8"
        # Allow extra variables in .env without crashing
        extra = "ignore"


# Create a single instance — import this everywhere instead of
# creating new Settings() objects. This is the Singleton pattern.
settings = Settings()