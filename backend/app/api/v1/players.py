from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.ml_client.predictor import predictor
from app.models import Player
from app.schemas import PlayerProjectionRead, PlayerRead

router = APIRouter()


@router.get("", response_model=list[PlayerRead])
def list_players(
    team_id: str | None = None,
    db: Session = Depends(get_db),
) -> list[Player]:
    stmt = select(Player).order_by(Player.name)
    if team_id is not None:
        stmt = stmt.where(Player.team_id == team_id)
    return list(db.scalars(stmt).all())


@router.get("/{player_id}", response_model=PlayerRead)
def get_player_by_id(player_id: str, db: Session = Depends(get_db)) -> Player:
    player = db.get(Player, player_id)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.get("/{player_id}/projection", response_model=PlayerProjectionRead)
def player_projection(
    player_id: str, db: Session = Depends(get_db)
) -> PlayerProjectionRead:
    if db.get(Player, player_id) is None:
        raise HTTPException(status_code=404, detail="Player not found")
    proj = predictor.player_projection(player_id)
    return PlayerProjectionRead(
        player_id=proj.player_id,
        points=proj.points,
        rebounds=proj.rebounds,
        assists=proj.assists,
        model_version=proj.model_version,
    )
