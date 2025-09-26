"""
Helpers to compute per-project **effective** LLM settings.

Design goals:
- No imports at module top that cause circular dependencies.
- Query ProjectSettings lazily inside functions.
- Return a simple, typed container with the effective values.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from sqlalchemy.orm import Session
from .config import settings


@dataclass(frozen=True)
class EffectiveLLM:
    provider: str
    model: str
    api_base: str
    api_key: str


def _project_settings_row(db: Session, project_id: str):
    """
    Lazy import to avoid circular import at module load time.
    Returns the ProjectSettings row or None.
    """
    from app.models_settings import ProjectSettings  # local import by design
    return db.query(ProjectSettings).filter_by(project_id=project_id).first()


def _default_api_base_for(provider: str) -> str:
    # Reasonable default for local Ollama; others default to empty.
    if provider.lower() == "ollama":
        return settings.ollama_host
    return ""


def compute_effective_llm(db: Optional[Session], project_id: Optional[str]) -> EffectiveLLM:
    """
    Merge process-wide defaults with optional per-project overrides.
    If db or project_id is None, returns global defaults.
    """
    base_provider = settings.llm_provider
    base_model = settings.llm_model
    base_api_base = _default_api_base_for(base_provider)
    base_api_key = ""  # never store secrets in code; env/project holds it

    if not db or not project_id:
        return EffectiveLLM(base_provider, base_model, base_api_base, base_api_key)

    row = _project_settings_row(db, project_id)
    if not row:
        return EffectiveLLM(base_provider, base_model, base_api_base, base_api_key)

    provider = (row.llm_provider or base_provider).strip()
    model = (row.llm_model or base_model).strip()
    api_base = (row.api_base or _default_api_base_for(provider)).strip()
    api_key = (row.api_key or "").strip()

    return EffectiveLLM(provider, model, api_base, api_key)
