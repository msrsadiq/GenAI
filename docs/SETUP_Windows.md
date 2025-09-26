# Setup – Windows (Local Dev)

1. Install: Git, Python 3.11+, Node 20+, Docker Desktop.
2. Clone repo and enter folder:
   ```bash
   git clone <your_repo_url> Qube.AI && cd Qube.AI
   ```
3. Copy envs:
   ```bash
   cp infra/env.example .env
   ```
4. Start infra (Postgres, Qdrant, Redis):
   ```bash
   docker compose -f infra/docker-compose.yml up -d
   ```
5. Backend (Testing-Co-Pilot):
   ```bash
   cd services/testing-co-pilot
   python -m venv .venv && .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
6. Frontend (Next.js):
   ```bash
   cd ../../frontend/qubeai-web
   npm install
   npm run dev
   ```
