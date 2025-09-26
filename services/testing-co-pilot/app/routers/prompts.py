# app/routers/prompts.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pathlib import Path
import json
from typing import Dict, Optional

router = APIRouter()

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROMPTS_FILE = DATA_DIR / "prompts.json"

DEFAULT_PROMPTS = {
    "requirements.analyze": "Analyze the requirement text and extract entities, actors, and business rules.",
    "tests.generate": "Generate test cases (positive, negative, edge, security) from the requirement text.",
}

def _load() -> Dict[str, str]:
    DATA_DIR.mkdir(exist_ok=True)
    if not PROMPTS_FILE.exists():
        PROMPTS_FILE.write_text(json.dumps(DEFAULT_PROMPTS, indent=2), encoding="utf-8")
        return dict(DEFAULT_PROMPTS)
    try:
        return json.loads(PROMPTS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return dict(DEFAULT_PROMPTS)

def _save(data: Dict[str, str]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    PROMPTS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

class PromptIn(BaseModel):
    key: str
    text: str

@router.get("")
def list_prompts():
    """Return all prompt templates."""
    return _load()

@router.get("/{key}")
def get_prompt(key: str):
    """Return a single prompt by key."""
    data = _load()
    if key not in data:
        raise HTTPException(404, "Prompt not found")
    return {"key": key, "text": data[key]}

@router.put("")
def upsert_prompt(payload: PromptIn):
    """Create or update a prompt."""
    data = _load()
    data[payload.key] = payload.text
    _save(data)
    return {"ok": True}