"""
Minimal Ollama client with safe fallbacks.

- Reads global defaults from app.core.config.settings
- Can also compute *effective* per-project config using app.core.project_overrides
- Works without extra dependencies (uses urllib); will use httpx/requests if present
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Generator, Any
import json
import sys

# Prefer httpx -> requests -> urllib
_http_impl = None
try:
    import httpx as _http_impl  # type: ignore
except Exception:
    try:
        import requests as _http_impl  # type: ignore
    except Exception:
        _http_impl = None

import urllib.request
import urllib.error

from ...core.config import settings
from ...core.project_overrides import compute_effective_llm


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    """
    Tiny client for Ollama's /api/generate and /api/embeddings endpoints.

    Usage:
        client = OllamaClient.from_globals()
        text = client.generate("Say hi!")
        vecs = client.embed(["hello world", "goodbye"])
    """

    def __init__(self, host: str, model: str, embed_model: Optional[str] = None, timeout: float = 60.0):
        self.host = host.rstrip("/")
        self.model = model
        self.embed_model = embed_model or settings.ollama_embed_model
        self.timeout = timeout

    # ---------- Factories ----------

    @classmethod
    def from_globals(cls) -> "OllamaClient":
        """
        Uses process-wide defaults from settings (best for non-project calls).
        """
        if settings.llm_provider.lower() != "ollama":
            raise OllamaError(f"LLM provider is '{settings.llm_provider}', not 'ollama'. Please set per-project or global provider to 'ollama'.")
        return cls(settings.ollama_host, settings.llm_model, settings.ollama_embed_model)

    @classmethod
    def from_project(cls, db, project_id: str) -> "OllamaClient":
        """
        Computes effective settings for a project. Ensures provider is 'ollama'.
        """
        eff = compute_effective_llm(db, project_id)
        if eff.provider.lower() != "ollama":
            raise OllamaError(f"Project is configured for provider '{eff.provider}', not 'ollama'.")
        model = eff.model or settings.llm_model
        host = eff.api_base or settings.ollama_host
        return cls(host, model, settings.ollama_embed_model)

    # ---------- HTTP helpers ----------

    def _post_json(self, path: str, payload: Dict[str, Any], stream: bool = False):
        url = f"{self.host}{path}"
        data = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}

        if _http_impl is not None:
            if hasattr(_http_impl, "post"):  # requests-like
                resp = _http_impl.post(url, data=data, headers=headers, timeout=self.timeout, stream=stream)
                if getattr(resp, "status_code", 200) >= 400:
                    raise OllamaError(f"Ollama HTTP {resp.status_code}: {resp.text}")
                if stream and hasattr(resp, "iter_lines"):
                    return (json.loads(line) for line in resp.iter_lines() if line)
                return resp.json()
            else:
                # httpx
                with _http_impl.Client(timeout=self.timeout) as client:
                    resp = client.post(url, content=data, headers=headers)
                    if resp.status_code >= 400:
                        raise OllamaError(f"Ollama HTTP {resp.status_code}: {resp.text}")
                    return resp.json()

        # urllib fallback
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                body = r.read().decode("utf-8")
                if stream:
                    # Ollama streams line-delimited JSON; urllib fallback returns whole body
                    # so we fake a single-chunk stream
                    return (json.loads(line) for line in body.splitlines() if line.strip())
                return json.loads(body)
        except urllib.error.HTTPError as e:
            raise OllamaError(f"Ollama HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')}") from e
        except urllib.error.URLError as e:
            raise OllamaError(f"Ollama connection error: {e}") from e

    # ---------- API methods ----------

    def generate(self, prompt: str, stream: bool = False, options: Optional[Dict[str, Any]] = None) -> str | Generator[str, None, None]:
        """
        Call /api/generate.
        If stream=False, returns the full response text.
        If stream=True, returns a generator of partial strings.
        """
        payload = {"model": self.model, "prompt": prompt, "stream": stream}
        if options:
            payload["options"] = options

        if stream:
            def gen():
                for item in self._post_json("/api/generate", payload, stream=True):
                    # requests/httpx yield bytes or str lines; ensure dict
                    if isinstance(item, (bytes, str)):
                        try:
                            item = json.loads(item)
                        except Exception:
                            continue
                    part = item.get("response", "")
                    if part:
                        yield part
            return gen()

        data = self._post_json("/api/generate", payload)
        return data.get("response", "")

    def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Call /api/embeddings for each text (Ollama API takes a single 'prompt' per call).
        Returns list of vector embeddings.
        """
        vecs: List[List[float]] = []
        for t in texts:
            payload = {"model": self.embed_model, "prompt": t}
            data = self._post_json("/api/embeddings", payload)
            emb = data.get("embedding")
            if not isinstance(emb, list):
                raise OllamaError("Unexpected embeddings response shape")
            vecs.append(emb)
        return vecs