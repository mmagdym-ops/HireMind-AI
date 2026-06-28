# Docker assets

Primary orchestration is defined in the root `docker-compose.yml`.

## Service Dockerfiles

- `backend/Dockerfile` — Python 3.12 FastAPI image
- `frontend/Dockerfile` — Node 20 development image

## Usage

```bash
docker compose up --build
```
