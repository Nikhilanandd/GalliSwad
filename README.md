# GalliSwad Backend

Production-oriented FastAPI backend for discovering and reviewing local Indian street-food stalls.

## Stack

- Python
- FastAPI
- PostgreSQL with PostGIS
- SQLAlchemy ORM
- Alembic migrations
- Redis caching
- Docker and Docker Compose
- JWT authentication

## Key capabilities

- Vendor authentication and stall management
- QR-code generation for every stall
- Geo-verified reviews limited to users within 50 meters
- Nearby stall discovery with PostGIS distance queries
- Popular dish aggregation from vendor metadata and review mentions
- Vendor analytics endpoints
- Street-food trails and community stall suggestions
- Photo uploads through local storage or S3-compatible storage

## Quick start

1. Copy `.env.example` to `.env` and adjust secrets.
2. Start the stack:

```bash
docker compose up --build
```

3. Run migrations:

```bash
docker compose exec api alembic upgrade head
```

4. Seed sample data:

```bash
docker compose exec api python -m app.db.seed
```

5. Open docs at `http://localhost:8000/docs`.

## Local dev with uv

1. Install dependencies:

```bash
uv sync
```

2. Start local infra services:

```bash
docker compose up -d db redis
```

3. Run migrations:

```bash
PYTHONPATH=. uv run alembic -c alembic.ini upgrade head
```

4. Seed sample data:

```bash
PYTHONPATH=. uv run python -m app.db.seed
```

5. Run API locally:

```bash
PYTHONPATH=. uv run uvicorn app.main:app --app-dir . --reload
```

## Main API groups

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/stalls`
- `GET /api/v1/stalls/nearby`
- `POST /api/v1/reviews`
- `GET /api/v1/stalls/{stall_id}/reviews`
- `GET /api/v1/stalls/{stall_id}/popular-foods`
- `GET /api/v1/trails`

## Notes

- Reviews are keyed by hashed device identifier plus stall and date.
- PostGIS geography columns are used for `ST_DWithin` and `ST_Distance` queries.
- Redis caches nearby search results for short-lived repeated lookups.
- The project keeps optional features in the schema from day one: crowd stats, stall suggestions, trails, hygiene score, and device trust scoring.
