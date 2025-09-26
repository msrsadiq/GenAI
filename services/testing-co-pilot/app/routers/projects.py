# app/routers/projects.py
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from datetime import datetime

from ..core.db import get_db
from ..models import Project

router = APIRouter()

class ProjectIn(BaseModel):
    """Payload for creating/updating a project."""
    name: str = Field(..., min_length=1)
    domain: str = Field(..., min_length=1)
    brief: str = ""
    tech_stack: str = ""
    figma_url: str = ""
    app_url: str = ""
    compliances: str = ""

class ProjectOut(ProjectIn):
    """Public project response shape."""
    id: str
    created_at: datetime
    updated_at: datetime

def _exists_name(db: Session, name: str, exclude_id: Optional[str] = None) -> bool:
    """Return True if a project by *name* already exists (case-insensitive)."""
    q = db.query(Project).filter(func.lower(Project.name) == name.lower())
    if exclude_id:
        q = q.filter(Project.id != exclude_id)
    return db.query(q.exists()).scalar()

def _backfill_empty_domains(db: Session) -> None:
    """Fix legacy rows where domain is empty to avoid response validation crashes."""
    rows = db.query(Project).filter(
        or_(Project.domain == None, func.trim(Project.domain) == "")
    ).all()
    changed = 0
    for r in rows:
        r.domain = "General"
        changed += 1
    if changed:
        db.commit()

@router.post("", response_model=ProjectOut)
def create_project(payload: ProjectIn, db: Session = Depends(get_db)):
    """Create a new project; enforce unique name (case-insensitive)."""
    if _exists_name(db, payload.name):
        raise HTTPException(status_code=409, detail="Project name already exists")
    p = Project(**payload.model_dump())
    db.add(p)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Project name already exists")
    db.refresh(p)
    return p

@router.get("", response_model=List[ProjectOut])
def list_projects(q: Optional[str] = None, db: Session = Depends(get_db)):
    """List projects (optionally fuzzy search by name/domain/brief)."""
    _backfill_empty_domains(db)
    query = db.query(Project)
    if q:
        like = f"%{q.lower()}%"
        query = query.filter(
            or_(
                func.lower(Project.name).like(like),
                func.lower(Project.domain).like(like),
                func.lower(Project.brief).like(like),
            )
        )
    return query.order_by(Project.created_at.desc()).all()

@router.get("/{pid}", response_model=ProjectOut)
def get_project(pid: str, db: Session = Depends(get_db)):
    """Fetch a single project by id."""
    _backfill_empty_domains(db)
    p = db.query(Project).get(pid)
    if not p:
        raise HTTPException(404, "Not found")
    return p

@router.patch("/{pid}", response_model=ProjectOut)
def update_project(pid: str, payload: ProjectIn, db: Session = Depends(get_db)):
    """Update an existing project; keep name unique."""
    p = db.query(Project).get(pid)
    if not p:
        raise HTTPException(404, "Not found")
    if _exists_name(db, payload.name, exclude_id=pid):
        raise HTTPException(status_code=409, detail="Project name already exists")
    for k, v in payload.model_dump().items():
        setattr(p, k, v)
    p.updated_at = datetime.utcnow()
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: str, db: Session = Depends(get_db)):
    proj = db.get(Project, project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    try:
        db.delete(proj)  # cascades handle children
        db.commit()
    except Exception as e:
        db.rollback()
        # Give a readable error; 409 is appropriate for constraint issues
        raise HTTPException(status_code=409, detail=f"Cannot delete project: {e}")
    return Response(status_code=204)