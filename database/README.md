# Database

PostgreSQL initialization scripts and migration references.

## Structure

- `init/` — Scripts executed on first Docker container startup
- Alembic migrations live in `backend/alembic/versions/`

## Local Setup

```bash
docker compose up postgres -d
cd backend && alembic upgrade head
```

## Connection

Default connection string (see root `.env.example`):

```
postgresql+asyncpg://resume_screening:resume_screening_secret@localhost:5432/resume_screening
```
