"""
Central configuration (process-wide defaults).

Reads from environment / .env and provides sane defaults for local dev.
This file has **no DB imports** to avoid circular dependencies.
"""
from __future__ import annotations

import os
from typing import List

# Load .env if python-dotenv is available (safe no-op otherwise)
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass


def _get_bool(name: str, default: bool) -> bool:
    v = (os.getenv(name) or "").strip().lower()
    if not v:
        return default
    return v in ("1", "true", "yes", "y", "on")


def _csv(name: str, default_csv: str) -> List[str]:
    raw = os.getenv(name) or default_csv
    return [x.strip() for x in raw.split(",") if x.strip()]


class Settings:
    """
    Lightweight settings holder (no pydantic dependency required).
    All values are strings/bools/lists to keep it simple.
    """

    # --- App ---
    app_env: str = os.getenv("APP_ENV", "dev")
    app_secret: str = os.getenv("APP_SECRET", "change_me")
    debug: bool = _get_bool("DEBUG", True)

    # --- Server / CORS ---
    cors_origins: List[str] = _csv(
        "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    )

    # --- Database ---
    # Use a *relative* SQLite by default; db.py will make it absolute.
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./qubeai.db")

    # --- Vector / RAG ---
    vector_backend: str = os.getenv("VECTOR_BACKEND", "memory")  # or "chroma"
    chroma_path: str = os.getenv("CHROMA_PATH", ".chroma")

    # --- Global LLM defaults (per-project overrides may replace these) ---
    llm_provider: str = os.getenv("LLM_PROVIDER", "ollama")  # ollama|openai|anthropic|google|azure-openai
    llm_model: str = os.getenv("LLM_MODEL", "llama3.1:8b")
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    ollama_embed_model: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")


# A singleton used across the app
settings = Settings()
