# app/routers/rag.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict
from datetime import datetime

router = APIRouter()

# In-memory project->list[doc] store (replace with Chroma/PGVector later)
_STORE: Dict[str, List[Dict]] = {}

class IngestIn(BaseModel):
    project_id: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
    source: str = ""

class SearchIn(BaseModel):
    project_id: str = Field(..., min_length=1)
    query: str = Field(..., min_length=1)
    top_k: int = 5

def _chunk(text: str) -> List[str]:
    # naive sentence-ish splitting; good enough for MVP
    parts = [p.strip() for p in text.replace("\n", " ").split(".") if p.strip()]
    return [p + "." for p in parts]

@router.post("/ingest")
def ingest(payload: IngestIn):
    """Ingest text into a simple in-memory store for the given project."""
    chunks = _chunk(payload.text)
    docs = _STORE.setdefault(payload.project_id, [])
    now = datetime.utcnow().isoformat()
    for c in chunks:
        docs.append({"text": c, "source": payload.source, "ingested_at": now})
    return {"ok": True, "chunks_added": len(chunks)}

@router.post("/search/advanced")
def search_advanced(payload: SearchIn):
    """
    Very simple keyword-based search. Returns top_k chunks ranked by
    keyword overlap (not a vector search; swap later when vector DB is ready).
    """
    docs = _STORE.get(payload.project_id, [])
    if not docs:
        return {"hits": []}

    q_terms = {t.lower() for t in payload.query.split() if len(t) > 2}
    scored = []
    for d in docs:
        text = d["text"]
        terms = {t.lower().strip(",.!?") for t in text.split()}
        overlap = len(q_terms & terms)
        if overlap:
            scored.append((overlap, d))
    scored.sort(key=lambda t: t[0], reverse=True)
    hits = [{"score": s, "text": d["text"], "source": d["source"]} for s, d in scored[: payload.top_k]]
    return {"hits": hits}