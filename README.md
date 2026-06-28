# AI Resume Screening & Candidate Ranking Platform

Production-quality AI SaaS platform for resume parsing, candidate ranking, and hiring analytics.

## Architecture

```
├── frontend/           React + TypeScript + Vite
├── backend/            FastAPI + SQLAlchemy + PostgreSQL
├── machine-learning/   ML/NLP pipelines (future)
├── database/           Database initialization scripts
├── infrastructure/     Deployment and infra configs
├── docker/             Docker-related assets
├── scripts/            Development and utility scripts
├── docs/               Project documentation
└── tests/              Cross-service integration tests
```

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React, TypeScript, Vite, TailwindCSS, Shadcn UI, TanStack Query |
| Backend | Python 3.12, FastAPI, SQLAlchemy, Alembic, Pydantic, JWT |
| Database | PostgreSQL |
| Infrastructure | Docker, Docker Compose |
| Testing | pytest, Vitest |

## Prerequisites

- Node.js 20+
- Python 3.12+
- Docker & Docker Compose
- PostgreSQL 16+ (or use Docker)

## Quick Start

### With Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development

**Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp ../.env.example ../.env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

The codebase follows **Clean Architecture** with:

- Repository Pattern
- Service Layer
- Dependency Injection
- Feature-based frontend modules

## Development

| Command | Location | Description |
|---------|----------|-------------|
| `npm run dev` | frontend | Start dev server |
| `npm run build` | frontend | Production build |
| `npm run lint` | frontend | ESLint |
| `pytest` | backend | Run backend tests |
| `black .` | backend | Format Python code |
| `mypy app` | backend | Type checking |

## Environment Variables

See [.env.example](.env.example) for all configuration options.

## License

Proprietary — All rights reserved.
