# app/routers/tests.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

router = APIRouter()

class AdvancedOption(BaseModel):
    """Optional toggles to influence generation behavior."""
    key: str
    enabled: bool = True

class GenerateRequest(BaseModel):
    """Contract for generating test cases via the generator."""
    project_id: str = Field(..., min_length=1)
    test_type: str = "Functional Testing"
    requirement_text: str = Field(..., min_length=1)
    search_queries: List[str] = []
    advanced_options: List[AdvancedOption] = []

class TestCase(BaseModel):
    """Structured test case result."""
    title: str
    steps: List[str]
    expected: str
    test_type: str
    priority: str = "Medium"

class GenerateResponse(BaseModel):
    tests: List[TestCase]
    created_at: datetime

def _heuristic_generate(req: GenerateRequest) -> List[TestCase]:
    """
    A lightweight generator that produces Positive/Negative/Edge/Security templates.
    This is intentionally deterministic and does not require an external LLM.
    """
    base = req.requirement_text.strip()
    if not base.endswith("."):
        base += "."
    prefixes = ["Positive", "Negative", "Edge"]
    enabled = {o.key.lower(): o.enabled for o in req.advanced_options}
    if not enabled.get("add edge cases", True):
        prefixes = [p for p in prefixes if p != "Edge"]
    if enabled.get("security scenarios", False) and "Security" not in prefixes:
        prefixes.append("Security")
    tests: List[TestCase] = []
    for p in prefixes:
        tests.append(TestCase(
            title=f"{p} - {req.test_type}",
            steps=[
                "Navigate to the relevant module/screen.",
                f"Perform the action described: {base}",
                "Capture result and logs."
            ],
            expected=f"System behaves as expected for {p.lower()} scenario based on: {base}",
            test_type=req.test_type,
            priority="High" if p in ("Negative", "Security") else "Medium"
        ))
    return tests

@router.post("/generate", response_model=GenerateResponse)
def generate_tests(req: GenerateRequest):
    """Generate a list of test cases from requirement text and options."""
    try:
        tests = _heuristic_generate(req)
        return GenerateResponse(tests=tests, created_at=datetime.utcnow())
    except Exception as e:
        raise HTTPException(400, str(e))