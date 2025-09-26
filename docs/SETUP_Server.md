# Setup – Server (Linux)

- Use Docker and docker-compose.
- Configure volumes for Postgres, Qdrant, Redis.
- Reverse proxy (Caddy/Nginx) to expose frontend and backend.
- Add TLS (Let's Encrypt).

Quick start:
```bash
cp infra/env.example .env
docker compose -f infra/docker-compose.yml up -d
```
