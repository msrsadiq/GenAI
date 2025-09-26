# app/routers/health.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from ..core.db import get_db
from ..core.settings_runtime import get_runtime_config

router = APIRouter()

@router.get("/ping")
def ping():
    """Basic liveness endpoint."""
    return {"ok": True, "message": "pong"}

@router.get("/db")
def db_health(db: Session = Depends(get_db)):
    """Check DB connectivity with a trivial SELECT 1."""
    db.execute(text("SELECT 1"))
    return {"ok": True}

@router.get("/runtime")
def runtime():
    """Expose a sanitized runtime configuration snapshot."""
    return get_runtime_config()
