# Architecture Overview

## System Context

```mermaid
flowchart TB
    subgraph client [Client]
        Web[React Frontend]
    end

    subgraph api [API Layer]
        FastAPI[FastAPI Backend]
    end

    subgraph data [Data Layer]
        PG[(PostgreSQL)]
    end

    subgraph ml [ML Layer - Future]
        ML[ML Pipelines]
    end

    Web -->|REST /api/v1| FastAPI
    FastAPI --> PG
    FastAPI -.-> ML
```

## Backend Layers

| Layer | Responsibility |
|-------|----------------|
| `api/` | HTTP routes, request/response handling |
| `services/` | Business logic orchestration |
| `repositories/` | Data access abstraction |
| `models/` | SQLAlchemy ORM entities |
| `schemas/` | Pydantic validation models |
| `core/` | Config, security, logging, exceptions |

## Frontend Layers

| Layer | Responsibility |
|-------|----------------|
| `pages/` | Route-level page components |
| `features/` | Domain-specific modules |
| `components/` | Shared UI and layout |
| `lib/` | API client, utilities, query config |

## Authentication Flow (Skeleton)

1. Client submits credentials to `POST /api/v1/auth/login`
2. Backend validates and returns JWT access + refresh tokens
3. Protected routes require `Authorization: Bearer <token>`
4. `GET /api/v1/auth/me` returns the authenticated user
