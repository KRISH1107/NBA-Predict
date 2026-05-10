"""Seed the database with a small, deterministic dataset.

Idempotent: teams and players are inserted only if missing; games are
re-synced on every run so `tipoff_at` stays in the near future for a nice
dev UX.

Run manually:

    python -m app.services.seed
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Game, Player, Team


TEAMS: list[dict] = [
    {"id": "bos", "abbr": "BOS", "name": "Boston Celtics", "conference": "East"},
    {"id": "nyk", "abbr": "NYK", "name": "New York Knicks", "conference": "East"},
    {"id": "mil", "abbr": "MIL", "name": "Milwaukee Bucks", "conference": "East"},
    {"id": "phi", "abbr": "PHI", "name": "Philadelphia 76ers", "conference": "East"},
    {"id": "den", "abbr": "DEN", "name": "Denver Nuggets", "conference": "West"},
    {"id": "lal", "abbr": "LAL", "name": "Los Angeles Lakers", "conference": "West"},
    {"id": "gsw", "abbr": "GSW", "name": "Golden State Warriors", "conference": "West"},
    {"id": "dal", "abbr": "DAL", "name": "Dallas Mavericks", "conference": "West"},
]


PLAYERS: list[dict] = [
    {"id": "tatum", "team_id": "bos", "name": "Jayson Tatum", "position": "SF"},
    {"id": "brown", "team_id": "bos", "name": "Jaylen Brown", "position": "SG"},
    {"id": "brunson", "team_id": "nyk", "name": "Jalen Brunson", "position": "PG"},
    {"id": "giannis", "team_id": "mil", "name": "Giannis Antetokounmpo", "position": "PF"},
    {"id": "embiid", "team_id": "phi", "name": "Joel Embiid", "position": "C"},
    {"id": "jokic", "team_id": "den", "name": "Nikola Jokic", "position": "C"},
    {"id": "lebron", "team_id": "lal", "name": "LeBron James", "position": "SF"},
    {"id": "curry", "team_id": "gsw", "name": "Stephen Curry", "position": "PG"},
    {"id": "luka", "team_id": "dal", "name": "Luka Doncic", "position": "PG"},
]


# (id, home, away, day_offset_from_today)
GAME_MATCHUPS: list[tuple[str, str, str, int]] = [
    ("g-1", "bos", "nyk", 0),
    ("g-2", "den", "lal", 1),
    ("g-3", "mil", "phi", 2),
    ("g-4", "gsw", "dal", 3),
]


def _seed_teams(db: Session) -> None:
    existing = {t.id for t in db.scalars(select(Team)).all()}
    new_rows = [Team(**t) for t in TEAMS if t["id"] not in existing]
    if new_rows:
        db.add_all(new_rows)


def _seed_players(db: Session) -> None:
    existing = {p.id for p in db.scalars(select(Player)).all()}
    new_rows = [Player(**p) for p in PLAYERS if p["id"] not in existing]
    if new_rows:
        db.add_all(new_rows)


def _seed_games(db: Session) -> None:
    base = datetime.now(timezone.utc).replace(hour=23, minute=30, second=0, microsecond=0)
    existing = {g.id: g for g in db.scalars(select(Game)).all()}

    for gid, home, away, day_offset in GAME_MATCHUPS:
        tipoff = base + timedelta(days=day_offset)
        row = existing.get(gid)
        if row is None:
            db.add(
                Game(
                    id=gid,
                    home_team_id=home,
                    away_team_id=away,
                    tipoff_at=tipoff,
                    status="scheduled",
                )
            )
        else:
            row.home_team_id = home
            row.away_team_id = away
            row.tipoff_at = tipoff
            row.status = "scheduled"


def seed() -> None:
    with SessionLocal() as db:
        _seed_teams(db)
        db.flush()  # ensure team PKs exist before players/games reference them
        _seed_players(db)
        _seed_games(db)
        db.commit()


if __name__ == "__main__":
    seed()
    print("Seed complete.")
