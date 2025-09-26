"""
In-memory RAG store (per process). Good for local dev and unit tests.

- add(project_id, chunks)
- search(project_id, query, top_k, embedder=None)
  - If embedder is provided, uses cosine similarity on embeddings
  - Else falls back to simple keyword overlap scoring
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from math import sqrt

# Store shape: { project_id: [ { "text": str, "meta": dict, "vec": Optional[List[float]] } ] }
_STORE: Dict[str, List[Dict[str, Any]]] = {}


def _cosine(a: List[float], b: List[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = sqrt(sum(x * x for x in a)) or 1.0
    nb = sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


class MemoryStore:
    """
    Very simple in-memory doc store. Not thread-safe across processes.
    """

    def add(self, project_id: str, chunks: List[Dict[str, Any]], embedder=None) -> int:
        """
        chunks: list of dicts with at least {"text": str, "meta": dict}
        If embedder provided, computes and stores vector "vec" for each chunk.
        """
        docs = _STORE.setdefault(project_id, [])
        texts = [c["text"] for c in chunks]
        vecs: Optional[List[List[float]]] = None
        if embedder:
            try:
                vecs = embedder(texts)
            except Exception:
                vecs = None  # fallback: still store text/meta
        for i, c in enumerate(chunks):
            entry = {"text": c["text"], "meta": c.get("meta", {})}
            if vecs is not None:
                entry["vec"] = vecs[i]
            docs.append(entry)
        return len(chunks)

    def search(self, project_id: str, query: str, top_k: int = 5, embedder=None) -> List[Dict[str, Any]]:
        docs = _STORE.get(project_id, [])
        if not docs:
            return []

        # If we have vectors for all docs AND an embedder, use cosine similarity
        if embedder and all("vec" in d for d in docs):
            try:
                qv = embedder([query])[0]
                scored: List[Tuple[float, Dict[str, Any]]] = [(_cosine(qv, d["vec"]), d) for d in docs]  # type: ignore
                scored.sort(key=lambda t: t[0], reverse=True)
                return [{"score": float(s), "text": d["text"], "meta": d.get("meta", {})} for s, d in scored[:top_k]]
            except Exception:
                pass  # fallback to keyword

        # keyword overlap fallback
        q_terms = {t.lower() for t in query.split() if len(t) > 2}
        scored_kw: List[Tuple[int, Dict[str, Any]]] = []
        for d in docs:
            terms = {t.lower().strip(",.!?") for t in d["text"].split()}
            overlap = len(q_terms & terms)
            if overlap:
                scored_kw.append((overlap, d))
        scored_kw.sort(key=lambda t: t[0], reverse=True)
        return [{"score": float(s), "text": d["text"], "meta": d.get("meta", {})} for s, d in scored_kw[:top_k]]