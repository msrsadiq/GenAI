"""
Factory for RAG stores. Currently returns in-memory store.
Later you can switch to Chroma/PGVector here without touching routers.
"""

from __future__ import annotations

from .store_memory import MemoryStore

# Singleton instance (fine for dev)
_memory = MemoryStore()

def get_store(kind: str = "memory"):
    if kind == "memory":
        return _memory
    # Add other kinds ("chroma", "pgvector") later
    raise ValueError(f"Unknown store kind: {kind}")