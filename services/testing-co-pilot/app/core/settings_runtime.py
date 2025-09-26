"""
Public helper to get a **runtime config** snapshot,
optionally including per-project effective LLM settings.

This is safe for use in routers/services without creating import loops.
"""
from __future__ import annotations

from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from .config import settings
from .project_overrides import compute_effective_llm


def get_runtime_config(db: Optional[Session] = None, project_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Returns a dict with the important runtime knobs for UI or diagnostics.
      - Always includes app/db/cors/vector defaults
      - If db+project_id provided, also includes effective LLM settings for that project
    """
    llm_eff = compute_effective_llm(db, project_id)

    return {
        "app": {
            "env": settings.app_env,
            "debug": settings.debug,
        },
        "database": {
            "url": settings.database_url,  # NOTE: raw value; db.py resolves path for sqlite
        },
        "cors": {
            "origins": settings.cors_origins,
        },
        "vector": {
            "backend": settings.vector_backend,
            "chroma_path": settings.chroma_path,
        },
        "llm": {
            "provider": llm_eff.provider,
            "model": llm_eff.model,
            "api_base": llm_eff.api_base,
            # NEVER echo secrets in logs/UI in prod; include here only if you explicitly need it.
            "has_api_key": bool(llm_eff.api_key),
        },
    }