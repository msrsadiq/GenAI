"""
High-level Retriever that:
- chunks text,
- stores chunks via a pluggable store (memory for now),
- optionally uses Ollama embeddings if provider is 'ollama'.

This file name follows your request: 'retriver.py'.
(See note below for an optional 'retriever.py' shim to preserve older imports.)
"""

from __future__ import annotations

from typing import Dict, List, Optional, Any
from datetime import datetime

from ...core.config import settings
from ...core.project_overrides import compute_effective_llm
from .chunker import chunk_text
from .store_factory import get_store
from ..llm.ollama_client import OllamaClient, OllamaError


class Retriever:
    def __init__(self):
        self.store = get_store("memory")

    def _maybe_embedder(self, db, project_id: Optional[str]):
        """
        Returns a callable: List[str] -> List[List[float]]
        if the effective provider is ollama; else returns None.
        """
        if not project_id:
            return None
        eff = compute_effective_llm(db, project_id)
        if eff.provider.lower() != "ollama":
            return None
        try:
            client = OllamaClient.from_project(db, project_id)
        except OllamaError:
            return None
        return client.embed

    # ---------- Public API ----------

    def ingest_text(self, db, project_id: str, text: str, source: str = "") -> Dict[str, Any]:
        """
        Chunk and store text for a project. If Ollama embeddings are available,
        they will be computed and stored; otherwise only raw text is stored.
        """
        chunks = [{"text": c, "meta": {"source": source, "ingested_at": datetime.utcnow().isoformat()}} for c in chunk_text(text)]
        embedder = self._maybe_embedder(db, project_id)
        added = self.store.add(project_id, chunks, embedder=embedder)
        return {"ok": True, "chunks_added": added, "embedded": bool(embedder)}

    def search(self, db, project_id: str, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Search indexed chunks. If embeddings available (and previously computed),
        uses vector cosine similarity; otherwise keyword overlap.
        """
        embedder = self._maybe_embedder(db, project_id)
        hits = self.store.search(project_id, query, top_k=top_k, embedder=embedder)
        return {"hits": hits}