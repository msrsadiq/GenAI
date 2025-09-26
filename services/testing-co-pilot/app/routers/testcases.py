# app/routers/testcases.py
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime

from ..core.db import get_db
from ..models import TestCase

router = APIRouter()

class TestCaseIn(BaseModel):
    """Single test case payload."""
    project_id: str = Field(..., min_length=1)
    requirement_id: Optional[str] = None
    title: str = Field(..., min_length=1)
    test_type: str = "Functional Testing"
    priority: str = "P2"
    steps: List[str] = []
    expected: List[str] = []
    data_sets: List[Any] = []

class TestCaseOut(TestCaseIn):
    id: str
    created_at: datetime

@router.get("", response_model=List[TestCaseOut])
def list_test_cases(project_id: str, db: Session = Depends(get_db)):
    return db.query(TestCase).filter(TestCase.project_id == project_id).order_by(TestCase.created_at.desc()).all()

@router.post("", response_model=TestCaseOut)
def create_test_case(payload: TestCaseIn, db: Session = Depends(get_db)):
    tc = TestCase(**payload.model_dump())
    db.add(tc); db.commit(); db.refresh(tc)
    return tc

class BulkIn(BaseModel):
    project_id: str
    requirement_id: Optional[str] = None
    items: List[TestCaseIn]

@router.post("/bulk", response_model=List[TestCaseOut])
def bulk_create_cases(payload: BulkIn, db: Session = Depends(get_db)):
    out = []
    for item in payload.items:
        data = item.model_dump()
        data["project_id"] = payload.project_id
        data["requirement_id"] = payload.requirement_id
        tc = TestCase(**data)
        db.add(tc)
        out.append(tc)
    db.commit()
    for tc in out:
        db.refresh(tc)
    return out

@router.get("/{case_id}", response_model=TestCaseOut)
def get_test_case(case_id: str, db: Session = Depends(get_db)):
    tc = db.query(TestCase).get(case_id)
    if not tc:
        raise HTTPException(404, "Not found")
    return tc

@router.delete("/{case_id}")
def delete_test_case(case_id: str, db: Session = Depends(get_db)):
    tc = db.query(TestCase).get(case_id)
    if not tc:
        raise HTTPException(404, "Not found")
    db.delete(tc); db.commit()
    return {"ok": True}