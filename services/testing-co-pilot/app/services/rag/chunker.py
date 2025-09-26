"""
Lightweight text chunker for RAG.

- Normalizes whitespace
- Splits on sentence boundaries (naive)
- Packs sentences into chunks up to ~max_chars
"""

from __future__ import annotations

from typing import Iterable, List


def clean_text(text: str) -> str:
    return " ".join((text or "").replace("\r", " ").replace("\n", " ").split())


def _sentences(text: str) -> List[str]:
    # naive sentence splitting; good enough for MVP
    raw = clean_text(text)
    if not raw:
        return []
    parts = [p.strip() for p in raw.split(".") if p.strip()]
    return [p + "." for p in parts]


def chunk_text(text: str, max_chars: int = 800) -> List[str]:
    """
    Pack sentences into chunks close to max_chars without exceeding it.
    """
    sents = _sentences(text)
    out: List[str] = []
    cur: List[str] = []
    size = 0
    for s in sents:
        if size + len(s) + (1 if cur else 0) <= max_chars:
            cur.append(s)
            size += len(s) + (1 if cur else 0)
        else:
            if cur:
                out.append(" ".join(cur))
            cur = [s]
            size = len(s)
    if cur:
        out.append(" ".join(cur))
    return out