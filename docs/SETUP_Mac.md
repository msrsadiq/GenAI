# Setup – macOS (Local Dev)

1. Install: Homebrew, Python 3.11+, Node 20+, Docker Desktop.
2. Clone and enter:
   ```bash
   git clone <your_repo_url> Qube.AI && cd Qube.AI
   ```
3. Env and infra:
   ```bash
   cp infra/env.example .env
   docker compose -f infra/docker-compose.yml up -d
   ```
4. Backend:
   ```bash
   cd services/testing-co-pilot
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
5. Frontend:
   ```bash
   cd ../../frontend/qubeai-web
   npm install
   npm run dev
   ```
