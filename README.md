# Qube.AI (Fresh Implementation) — Phase 1

**Agents**  
- **Testing-Co-Pilot** (this phase)  
- API-Co-Pilot (next)  
- Auto-Co-Pilot (next)

**Tech (Open‑Source only)**  
- Frontend: Next.js (React, TypeScript)  
- Backend: FastAPI (Python 3.11+)  
- Vector DB: Qdrant (RAG)  
- Relational DB: PostgreSQL  
- Cache/Queue: Redis  
- Search (optional): OpenSearch  
- Model Serving (local option): Ollama / vLLM / TGI (model‑agnostic)  
- Orchestration: Celery (for async long‑running tasks)  
- MCP: filesystem, git, browser (future phases)  

**This repo contains:**  
- `services/testing-co-pilot`: FastAPI microservice for requirements analysis, test generation, triage  
- `frontend/qubeai-web`: Next.js app (skeleton structure described)  
- `infra/`: docker‑compose, env templates  
- `docs/`: Tech learning, setup guides, user guide  
- `prompts/`: Prompt templates for Testing‑Co‑Pilot  
- `data/`: DB schema and seed examples

> See `docs/SETUP_Mac.md` or `docs/SETUP_Windows.md` to run locally.
┌─────────────────────────────────────────────────────────────┐
│                      QubeAI Platform                        │
├─────────────────────────────────────────────────────────────┤
│                    Frontend (Next.js)                       │
├─────────────────────────────────────────────────────────────┤
│                  API Gateway (FastAPI)                      │
├─────────────────────────────────────────────────────────────┤
│              Microservices Layer (Python)                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │TestMind  │  │API Agent │  │Automation│  │  Common  │     │
│  │          │  │(Future)  │  │ (Future) │  │ Services │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
├─────────────────────────────────────────────────────────────┤
│                    Data Layer  (RAG & MCP)                             │
│  ┌──────────────┐  ┌─────────┐  ┌──────────────────────┐    │
│  │ PostgreSQL   │  │  Redis  │  │  Vector DB (Chroma)  │    │
│  └──────────────┘  └─────────┘  └──────────────────────┘    │
├─────────────────────────────────────────────────────────────┤
│                  LLM Abstraction Layer                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │ OpenAI   │  │Anthropic │  │  Ollama  │  │  Custom  │     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
└─────────────────────────────────────────────────────────────┘