# app/routers/settings.py
from fastapi import APIRouter, Depends
from typing import Optional
from sqlalchemy.orm import Session

from ..core.db import get_db
from ..core.settings_runtime import get_runtime_config

router = APIRouter()

@router.get("/runtime")
def runtime(project_id: Optional[str] = None, db: Session = Depends(get_db)):
    """
    Return a sanitized runtime configuration snapshot.
    If project_id is provided, includes effective LLM settings for that project.
    """
    return get_runtime_config(db=db, project_id=project_id)