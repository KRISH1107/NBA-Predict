# NBA Predict

Predictive analytics for NBA games — win probabilities, player projections, and trends.

## Stack

- **Frontend**: Next.js 14 (App Router) + TypeScript + Tailwind
- **Backend**: FastAPI + SQLAlchemy + Alembic
- **Database**: PostgreSQL 16
- **ML**: XGBoost / scikit-learn (in `ml/` — trained offline, served via backend)

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

Then open:

- Frontend: http://localhost:3000
- Backend docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## Project layout

```
nba-predict/
├── frontend/     # Next.js app
├── backend/      # FastAPI app
├── ml/           # Training pipeline and model artifacts
├── infra/        # Postgres init, deployment configs
└── scripts/      # Dev / ops scripts
```

See the architecture doc for more detail on each layer.

## Seeding data

The backend supports two data sources:

**Mock seed** (fast, offline, deterministic) — 8 teams + 9 star players + 4 games.
Runs automatically on `docker compose up`. Manual run:

```bash
python -m app.services.seed
```

**Real NBA data** via the open [`nba_api`](https://github.com/swar/nba_api) package
— all 30 teams, every current-season player with a team, and the real upcoming
game schedule from stats.nba.com (no API key needed):

```bash
python -m app.services.ingest              # wipe + 7 days of upcoming games
python -m app.services.ingest --days 14    # two weeks of games
python -m app.services.ingest --no-wipe    # upsert without wiping
```

First run takes 10–30 seconds (players endpoint is ~500 rows; scoreboard is
one call per day). Rerun any time — upserts are idempotent.
