# app/routers/analysis.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..core.db import get_db
from ..models import Project, Requirement, TestCase

router = APIRouter()

@router.get("/coverage")
def coverage(project_id: str, db: Session = Depends(get_db)):
    """
    Return simple analytics for a project:
    - number of requirements
    - number of test cases
    - naive coverage ratio = testcases / max(requirements,1)
    """
    proj = db.query(Project).get(project_id)
    if not proj:
        raise HTTPException(404, "Project not found")

    req_count = db.query(Requirement).filter(Requirement.project_id == project_id).count()
    tc_count  = db.query(TestCase).filter(TestCase.project_id == project_id).count()
    coverage_ratio = tc_count / (req_count or 1)

    return {
        "project_id": project_id,
        "requirements": req_count,
        "testcases": tc_count,
        "coverage_ratio": round(coverage_ratio, 3),
    }
