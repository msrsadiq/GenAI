# app/routers/requirements.py
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, constr
from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from ..core.db import get_db
from ..models import Project, Requirement

router = APIRouter(prefix="/requirements", tags=["requirements"])

# ----- Pydantic Schemas (scoped to this router to avoid cross-import churn) -----

class RequirementIn(BaseModel):
    project_id: str
    title: constr(min_length=1)
    description: str = ""
    external_id: str = ""

class RequirementUpdate(BaseModel):
    title: Optional[constr(min_length=1)] = None
    description: Optional[str] = None
    external_id: Optional[str] = None

class RequirementOut(BaseModel):
    id: str
    project_id: str
    title: str
    description: str
    external_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # pydantic v2: serialize from ORM objects

# ----- Endpoints -----

@router.post("", response_model=RequirementOut, status_code=201)
def create_requirement(body: RequirementIn, db: Session = Depends(get_db)):
    proj = db.get(Project, body.project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")

    req = Requirement(
        project_id=body.project_id,
        title=body.title.strip(),
        description=body.description or "",
        external_id=body.external_id or "",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req

@router.get("", response_model=List[RequirementOut])
def list_requirements(
    project_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(Requirement)
    if project_id:
        q = q.filter(Requirement.project_id == project_id)
    return q.order_by(Requirement.created_at.desc()).all()

@router.get("/{requirement_id}", response_model=RequirementOut)
def get_requirement(requirement_id: str, db: Session = Depends(get_db)):
    req = db.get(Requirement, requirement_id)
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found")
    return req

@router.patch("/{requirement_id}", response_model=RequirementOut)
def update_requirement(requirement_id: str, body: RequirementUpdate, db: Session = Depends(get_db)):
    req = db.get(Requirement, requirement_id)
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found")

    if body.title is not None:
        req.title = body.title.strip()
    if body.description is not None:
        req.description = body.description
    if body.external_id is not None:
        req.external_id = body.external_id

    db.add(req)
    db.commit()
    db.refresh(req)
    return req

@router.delete("/{requirement_id}", status_code=204)
def delete_requirement(requirement_id: str, db: Session = Depends(get_db)):
    req = db.get(Requirement, requirement_id)
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found")
    db.delete(req)
    db.commit()
    return None