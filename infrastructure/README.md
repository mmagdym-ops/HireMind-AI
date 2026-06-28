# Infrastructure

Deployment and infrastructure configuration for the AI Resume Screening Platform.

## Contents

| Path | Purpose |
|------|---------|
| `docker/` | Shared Docker assets (see root `docker-compose.yml`) |
| `.github/workflows/` | CI/CD pipelines |

## Environments

- **Development** — Docker Compose with hot reload
- **Production** — To be configured in later phases

## Services

- `postgres` — PostgreSQL 16
- `backend` — FastAPI API server
- `frontend` — React Vite dev server
