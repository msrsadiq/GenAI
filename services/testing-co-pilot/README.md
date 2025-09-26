# Testing-Co-Pilot — Backend (FastAPI, SQLite, No-Docker)

Testing-Co-Pilot is the first agent of Qube.AI focused on QA activities:
- Manage Projects & Requirements (with version history)
- RAG for requirement/search context (default: in-memory, file-backed; zero extra services)
- Test generation via local LLM (Ollama): returns JSON test cases

---

## Stack
- **Runtime:** Python 3.11+ (works on 3.13 with memory RAG backend)
- **Web:** FastAPI + Uvicorn (reload on file changes)
- **DB:** SQLite (auto-created)
- **RAG:** In-memory vector store (JSONL on disk). Optional Chroma/Qdrant later.
- **LLM:** Ollama (local) — embeddings + text generation

---

## Folder layout

services/testing-co-pilot/
├─ .env.example
├─ requirements.txt
└─ app/
├─ main.py
├─ init.py
├─ core/
│ ├─ init.py
│ ├─ config.py
│ └─ db.py
├─ models.py
├─ schemas.py
└─ routers/
├─ init.py
├─ health.py
├─ projects.py
├─ requirements.py
├─ tests.py
└─ services/
├─ init.py
├─ llm/
│ ├─ init.py
│ └─ ollama_client.py
└─ rag/
├─ init.py
├─ chunker.py
├─ retriever.py
├─ store_factory.py
└─ store_memory.py
└─ prompts/
└─ testing/test_generation.md

> **Note:** Ensure the `__init__.py` files exist (even if empty). They make imports stable on Windows.

---

## Prerequisites
- Python 3.11+ (64-bit)
- PowerShell (Windows) or bash/zsh (macOS/Linux)
- **Ollama** (for embeddings + generate):
  - Install: https://ollama.com/download
  - Models (pull once):
    ```powershell
    ollama pull llama3.1:8b
    ollama pull nomic-embed-text
    ```

---

## Setup (Windows PowerShell)
```powershell
cd services\testing-co-pilot
copy .env.example .env
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

## Setup (macOS/Linux)
cd services/testing-co-pilot
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

## Test endpoints (PowerShell one-liners)

## These use Invoke-RestMethod to avoid quoting issues on Windows.

## Health
Invoke-RestMethod -Uri "http://localhost:8000/health"

## Create Project
Invoke-RestMethod -Uri "http://localhost:8000/projects" -Method POST -ContentType "application/json" -Body (@{ name="Demo E-Commerce"; domain="E-Commerce, Shopping"; brief="Online Shopping Application"; tech_stack="Next.js, FastAPI"; figma_url=""; app_url=""; compliances="GDPR" } | ConvertTo-Json)

## List Projects
Invoke-RestMethod -Uri "http://localhost:8000/projects"

## Create Requirement (replace <PROJECT_ID>)
Invoke-RestMethod -Uri "http://localhost:8000/requirements" -Method POST -ContentType "application/json" -Body (@{ project_id="<PROJECT_ID>"; title="User can login with email/password"; description="Lockout after 5 failures; accessible errors"; external_id="US-101" } | ConvertTo-Json)

## List Requirements (by project)
Invoke-RestMethod -Uri "http://localhost:8000/requirements?project_id=<PROJECT_ID>"

## Get Requirement (replace <REQUIREMENT_ID>)
Invoke-RestMethod -Uri "http://localhost:8000/requirements/<REQUIREMENT_ID>"

## Update Requirement (PATCH) (replace <REQUIREMENT_ID>)
Invoke-RestMethod -Uri "http://localhost:8000/requirements/<REQUIREMENT_ID>" -Method PATCH -ContentType "application/json" -Body (@{ description="Lockout after 5 failures; error text follows WCAG" } | ConvertTo-Json)

### Delete Requirement (DELETE) (replace <REQUIREMENT_ID>)
Invoke-RestMethod -Uri "http://localhost:8000/requirements/<REQUIREMENT_ID>" -Method DELETE

## RAG + Generation flow
### Ingest requirement text (creates vector entries)
Invoke-RestMethod -Uri "http://localhost:8000/rag/ingest" -Method POST -ContentType "application/json" -Body (@{
  project_id = "<PROJECT_ID>"
  source_id  = "R-1001"
  text       = "As a user, I can login with email/password. Lock out after 5 failures. Show accessible error messages."
  type       = "requirement"
} | ConvertTo-Json)

### Search similar context
Invoke-RestMethod -Uri "http://localhost:8000/rag/search" -Method POST -ContentType "application/json" -Body (@{
  project_id = "<PROJECT_ID>"
  query      = "login validation error messages lockout"
  top_k      = 6
} | ConvertTo-Json)

### Generate tests (RAG-boosted; returns JSON test cases)
Invoke-RestMethod -Uri "http://localhost:8000/tests/generate" -Method POST -ContentType "application/json" -Body (@{
  project_id          = "<PROJECT_ID>"
  requirement_id      = "R-1001"
  requirement_summary = "User can login with email/password; lockout after 5 failures"
  domain_context      = "B2C ecommerce"
} | ConvertTo-Json)


## Tip: To view full JSON in PowerShell:

$r = Invoke-RestMethod -Uri "http://localhost:8000/rag/search" -Method POST -ContentType "application/json" -Body (@{ project_id="<PROJECT_ID>"; query="login lockout"; top_k=6 } | ConvertTo-Json)
$r | ConvertTo-Json -Depth 10
$r.hits | Format-List *

## API reference (brief)

GET /health → { "status": "ok" }
POST /projects → create a project
GET /projects → list projects
GET /projects/{project_id} → get project
POST /requirements → create requirement (auto version=1 + version row)
GET /requirements?project_id=... → list by project
GET /requirements/{id} → get (with versions[])
PATCH /requirements/{id} → updates bump version and append to requirement_versions
DELETE /requirements/{id} → delete
POST /rag/ingest → split → embed (Ollama) → store (memory JSONL)
POST /rag/search → embed query → cosine → return hits
POST /tests/generate → RAG context → prompt → Ollama generate → JSON testcases (fallback available)


---

# 2) Architecture & Value README  
**Path:** `docs/Architecture_and_Business_Overview.md`

```md
# Qube.AI — Architecture & Business Overview

## What is it?
Qube.AI is an agentic QA platform. The first agent, **Testing-Co-Pilot**, accelerates QA by turning requirements into high-quality test assets, surfacing gaps, and improving coverage with retrieval-augmented reasoning.

---

## Why it matters (business value)
- **Faster test design:** minutes instead of days; reduce cycle time per user story.
- **Higher coverage:** RAG context + model prompts encourage EP/BVA/decision/state techniques.
- **Lower defect leakage:** earlier requirement gaps and edge cases → fewer escaped defects.
- **Lower cost of rework:** versioned requirements + traceability → quick impact analysis.
- **On-prem friendly:** runs locally with SQLite + memory RAG + Ollama; data stays in your environment.

---

## Tools & components
- **FastAPI** — lightweight, type-safe Python web service
- **SQLite** — zero-config DB for Phase-1 (migrate to Postgres later)
- **Ollama** — local LLM runtime (embeddings + text gen); swap models via `.env`
- **RAG store (Phase-1):** memory JSONL on disk; upgrade path to Chroma or Qdrant
- **Pydantic v2** — validation for request/response schemas
- **Uvicorn** — development server (autoreload), deployable behind gunicorn/uvicorn in prod

---

## High-level architecture (Phase-1)

      +-------------------+
      |    Frontend (TBD) |
      +---------+---------+
                |
         HTTP/JSON REST
                |
       +--------v---------+
       |   FastAPI App    |
       |  (Testing-Co-Pilot)
       +--+----------+----+
          |          |
     Routers      Services
  (health, CRUD,  (LLM, RAG)
   rag, tests)
          |          |
          |     +----v--------------------+
          |     |  RAG Retriever          |
          |     |  - chunk -> embed ->    |
          |     |    store (memory)       |
          |     |  - search cosine        |
          |     +----+--------------------+
          |          |
+----------v--+ +---v--------------------+
| SQLite DB | | Ollama (local runtime) |
| projects | | - embeddings model |
| requirements| | - llama3.1:8b (text) |
| req_versions| +-----------------------+
+-------------+


**Request flow (generate tests):**
1. Client calls `/tests/generate` with requirement summary
2. Server queries `/rag/search` internally → collects top context chunks
3. Server builds a structured prompt (EP/BVA/decision/state hints)
4. Server calls Ollama → returns **only JSON** test cases (with a safe fallback)

---

## Data model (Phase-1)
- **projects**: basic metadata (name, domain, brief, links)
- **requirements**: title, description, version
- **requirement_versions**: append-only history on every update
> Phase-2 adds: **test_cases**, **defects**, **traces** (req↔test↔defect coverage)

---

## RAG design (Phase-1)
- **Embedding model:** `nomic-embed-text` (fast and good enough for requirement text)
- **Chunks:** ~800 chars with ~120 overlap (simple character chunking)
- **Store:** memory JSONL on disk (`.rag_store.jsonl`), cosine similarity
- **Upgrade path:** switch `.env` to `VECTOR_BACKEND=chroma` (or Qdrant), install backend, keep same APIs

---

## Security & data posture
- **Local-first:** All data stays on your machine by default
- **No external calls** except to the local Ollama service
- **Secrets**: `.env` (Phase-2 adds masking/rotation + per-project LLM settings)
- **PII/Compliance**: non-prod by default; add vault/KMS + Postgres + audit tables in later phases

---

## How it’s built (engineering POV)
- **Separation of concerns**
  - `routers/` — request/response, HTTP status, validation
  - `services/llm` — model clients (Ollama today; swap to vLLM/TGI later)
  - `services/rag` — chunking, embedding, storage adapters via a factory
  - `core/` — configuration, DB session
- **Robust JSON IO**
  - `/tests/generate` enforces JSON array output; tries to parse; otherwise returns a safe fallback.

---

## Deploy & scale (later)
- Replace SQLite with Postgres; add migrations
- Replace memory RAG with Chroma/Qdrant/Weaviate
- Add Celery + Redis for long-running jobs
- Frontend: Next.js with a minimal dashboard; auth & RBAC
- Integrations: Jira/ADO for importing stories and syncing test status

---

## Roadmap
1. **Traceability** — test_cases/defects/traces + coverage API
2. **RAG improvements** — hit metadata, dedupe, query expansion, filters (module/type)
3. **UI stubs** — Projects/Requirements, RAG search, Generate Tests
4. **Integrations** — Jira/ADO import; PRD/Figma ingestion
5. **NFRs** — auth, audit, export packs (CSV/Excel), rate limits, monitoring

---

## Business KPIs to watch
- Test design lead time per story
- % requirements with adequate acceptance criteria
- Coverage (req→test) and defect density by module
- Re-open rates & escaped defects
- Cycle time (ready → done)
