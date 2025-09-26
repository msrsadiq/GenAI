# app/routers/project_settings.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from datetime import datetime

from ..core.db import get_db
from ..models import Project
from ..models_settings import ProjectSettings

router = APIRouter()

class SettingsIn(BaseModel):
    """Incoming payload for LLM settings (per project)."""
    llm_provider: str = Field(default="ollama")
    llm_model: str = Field(default="llama3.1:8b")
    api_base: str = ""
    api_key: str = ""

class SettingsOut(SettingsIn):
    """Public response for LLM settings (per project)."""
    project_id: str
    updated_at: datetime

def _get_or_create(db: Session, pid: str) -> ProjectSettings:
    """Fetch settings row for pid or create one with defaults."""
    proj = db.query(Project).get(pid)
    if not proj:
        raise HTTPException(404, "Project not found")
    s = db.query(ProjectSettings).filter_by(project_id=pid).first()
    if not s:
        s = ProjectSettings(project_id=pid)
        db.add(s)
        db.commit()
        db.refresh(s)
    return s

@router.get("/{pid}/settings", response_model=SettingsOut)
def read_settings(pid: str, db: Session = Depends(get_db)):
    """Read the current LLM settings for a project."""
    s = _get_or_create(db, pid)
    return SettingsOut(
        project_id=s.project_id,
        llm_provider=s.llm_provider,
        llm_model=s.llm_model,
        api_base=s.api_base,
        api_key=s.api_key,
        updated_at=s.updated_at,
    )

@router.put("/{pid}/settings", response_model=SettingsOut)
def update_settings(pid: str, payload: SettingsIn, db: Session = Depends(get_db)):
    """Update and persist the LLM settings for a project."""
    s = _get_or_create(db, pid)
    s.llm_provider = payload.llm_provider
    s.llm_model = payload.llm_model
    s.api_base = payload.api_base or ""
    s.api_key = payload.api_key or ""
    db.add(s)
    db.commit()
    db.refresh(s)
    return SettingsOut(
        project_id=s.project_id,
        llm_provider=s.llm_provider,
        llm_model=s.llm_model,
        api_base=s.api_base,
        api_key=s.api_key,
        updated_at=s.updated_at,
    )