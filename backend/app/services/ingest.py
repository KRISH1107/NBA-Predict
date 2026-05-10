"""Pull real NBA data from ESPN's public JSON API.

Why ESPN and not stats.nba.com? stats.nba.com blocks or throttles most
non-browser clients, so requests time out. ESPN's `site.api.espn.com`
returns the same public data as JSON with no key needed and no tricks.

Run:

    python -m app.services.ingest              # wipe + 7 days of games
    python -m app.services.ingest --days 14    # two weeks of games
    python -m app.services.ingest --no-wipe    # upsert without wiping

Will move into `ml/nba_ml/data/ingest.py` when the real ML pipeline lands.
"""

from __future__ import annotations

import argparse
import logging
from datetime import date, datetime, timedelta, timezone
from typing import Any

import httpx
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Game, Player, Team

LOG = logging.getLogger("ingest")

ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
TIMEOUT = 30.0

EAST = {
    "ATL", "BOS", "BKN", "CHA", "CHI", "CLE", "DET", "IND",
    "MIA", "MIL", "NYK", "ORL", "PHI", "TOR", "WAS",
}
WEST = {
    "DAL", "DEN", "GSW", "HOU", "LAC", "LAL", "MEM", "MIN",
    "NOP", "OKC", "PHX", "POR", "SAC", "SAS", "UTA",
}

# ESPN uses slightly different tricodes than NBA.com for 6 teams. Normalize.
ESPN_TO_NBA_TRICODE = {
    "GS": "GSW",
    "NO": "NOP",
    "NY": "NYK",
    "SA": "SAS",
    "UTAH": "UTA",
    "WSH": "WAS",
}


def _conference(tricode: str) -> str:
    if tricode in EAST:
        return "East"
    if tricode in WEST:
        return "West"
    return "Unknown"


def _tricode(espn_abbr: str) -> str:
    return ESPN_TO_NBA_TRICODE.get(espn_abbr, espn_abbr)


def _get(client: httpx.Client, path: str, **params: Any) -> dict:
    """GET with one retry on transient failures."""
    url = f"{ESPN_BASE}{path}"
    for attempt in (1, 2):
        try:
            r = client.get(url, params=params)
            r.raise_for_status()
            return r.json()
        except (httpx.TimeoutException, httpx.HTTPError) as exc:
            if attempt == 2:
                raise
            LOG.warning("ESPN %s attempt %d failed (%s), retrying...", path, attempt, exc)
    return {}  # unreachable


def ingest_teams(db: Session, client: httpx.Client) -> dict[str, str]:
    """Load 30 teams. Returns espn_team_id -> nba_tricode map."""
    data = _get(client, "/teams")
    sports = data.get("sports", [])
    if not sports:
        raise RuntimeError("Unexpected ESPN teams response")
    items = sports[0]["leagues"][0]["teams"]

    espn_to_tricode: dict[str, str] = {}
    for item in items:
        t = item["team"]
        tri = _tricode(t["abbreviation"])
        espn_to_tricode[str(t["id"])] = tri

        existing = db.get(Team, tri)
        if existing is None:
            db.add(
                Team(
                    id=tri,
                    abbr=tri,
                    name=t["displayName"],
                    conference=_conference(tri),
                )
            )
        else:
            existing.abbr = tri
            existing.name = t["displayName"]
            existing.conference = _conference(tri)
    db.flush()
    LOG.info("Upserted %d teams", len(espn_to_tricode))
    return espn_to_tricode


def ingest_players(
    db: Session, client: httpx.Client, espn_to_tricode: dict[str, str]
) -> None:
    """Load rosters — one call per team, so 30 calls total."""
    total = 0
    for espn_team_id, tri in espn_to_tricode.items():
        try:
            data = _get(client, f"/teams/{espn_team_id}/roster")
        except Exception as exc:
            LOG.warning("Roster for %s failed: %s", tri, exc)
            continue

        for athlete in data.get("athletes", []):
            pid = str(athlete.get("id") or "")
            if not pid:
                continue
            name = (athlete.get("displayName") or f"Player {pid}")[:64]
            pos_data = athlete.get("position") or {}
            position = (pos_data.get("abbreviation") or "--")[:4]

            existing = db.get(Player, pid)
            if existing is None:
                db.add(Player(id=pid, team_id=tri, name=name, position=position))
            else:
                existing.team_id = tri
                existing.name = name
                existing.position = position
            total += 1
    db.flush()
    LOG.info("Upserted %d players", total)


def _parse_iso_utc(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def _normalize_status(raw: str) -> str:
    low = (raw or "").lower()
    if "final" in low:
        return "final"
    if "progress" in low or "halftime" in low or "live" in low:
        return "live"
    return "scheduled"


def ingest_games(
    db: Session,
    client: httpx.Client,
    valid_tricodes: set[str],
    days: int = 7,
) -> None:
    """Load games for today + the next `days - 1` days.

    Skips games where either team is a Play-In placeholder like 'Suns/Warriors'
    (ESPN returns these when the matchup hasn't been determined yet).
    """
    today = date.today()
    total = 0
    skipped = 0
    for i in range(days):
        d = today + timedelta(days=i)
        try:
            data = _get(client, "/scoreboard", dates=d.strftime("%Y%m%d"))
        except Exception as exc:
            LOG.warning("Scoreboard for %s failed: %s", d.isoformat(), exc)
            continue

        for event in data.get("events", []):
            gid = str(event.get("id") or "")
            if not gid:
                continue
            try:
                tipoff = _parse_iso_utc(event["date"])
            except Exception:
                tipoff = datetime.now(timezone.utc)

            comps = event.get("competitions", [])
            if not comps:
                continue
            competitors = comps[0].get("competitors", [])
            home = next((c for c in competitors if c.get("homeAway") == "home"), None)
            away = next((c for c in competitors if c.get("homeAway") == "away"), None)
            if not home or not away:
                continue
            home_tri = _tricode(home["team"]["abbreviation"])
            away_tri = _tricode(away["team"]["abbreviation"])

            if home_tri not in valid_tricodes or away_tri not in valid_tricodes:
                skipped += 1
                continue

            status_desc = (
                event.get("status", {}).get("type", {}).get("description", "")
            )
            status = _normalize_status(status_desc)

            existing = db.get(Game, gid)
            if existing is None:
                db.add(
                    Game(
                        id=gid,
                        home_team_id=home_tri,
                        away_team_id=away_tri,
                        tipoff_at=tipoff,
                        status=status,
                    )
                )
            else:
                existing.home_team_id = home_tri
                existing.away_team_id = away_tri
                existing.tipoff_at = tipoff
                existing.status = status
            total += 1
    db.flush()
    if skipped:
        LOG.info("Skipped %d games with placeholder teams (Play-In TBD)", skipped)
    LOG.info("Upserted %d games across %d day(s)", total, days)


def _wipe(db: Session) -> None:
    db.execute(delete(Game))
    db.execute(delete(Player))
    db.execute(delete(Team))
    db.flush()


def ingest(days: int = 7, wipe_first: bool = True) -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    headers = {
        "User-Agent": "nba-predict/0.1 (+local-dev)",
        "Accept": "application/json",
    }
    with httpx.Client(timeout=TIMEOUT, headers=headers, follow_redirects=True) as client:
        with SessionLocal() as db:
            if wipe_first:
                LOG.info("Wiping existing teams/players/games...")
                _wipe(db)
                db.commit()

            LOG.info("Ingesting teams from ESPN...")
            espn_to_tricode = ingest_teams(db, client)
            db.commit()
            valid_tricodes = set(espn_to_tricode.values())

            try:
                LOG.info("Ingesting rosters (30 team calls)...")
                ingest_players(db, client, espn_to_tricode)
                db.commit()
            except Exception as exc:
                LOG.warning("Player ingest failed, continuing: %s", exc)
                db.rollback()

            try:
                LOG.info("Ingesting games for next %d day(s)...", days)
                ingest_games(db, client, valid_tricodes, days=days)
                db.commit()
            except Exception as exc:
                LOG.warning("Game ingest failed, continuing: %s", exc)
                db.rollback()

            LOG.info("Ingest complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest NBA data from ESPN's public API.")
    parser.add_argument(
        "--days", type=int, default=7, help="Days of upcoming games to pull"
    )
    parser.add_argument(
        "--no-wipe",
        action="store_true",
        help="Upsert on top of existing rows instead of wiping first",
    )
    args = parser.parse_args()
    ingest(days=args.days, wipe_first=not args.no_wipe)
