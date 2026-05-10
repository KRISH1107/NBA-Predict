from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.ml_client.predictor import predictor
from app.models import Game
from app.schemas import GamePredictionRead, GameRead

router = APIRouter()


def _attach_prediction(game: Game) -> GameRead:
    wp = predictor.win_probability(game.home_team_id, game.away_team_id)
    return GameRead(
        id=game.id,
        home_team_id=game.home_team_id,
        away_team_id=game.away_team_id,
        tipoff_at=game.tipoff_at,
        status=game.status,
        prediction=GamePredictionRead(
            home_win_prob=wp.home_win_prob,
            away_win_prob=wp.away_win_prob,
            projected_spread=wp.projected_spread,
            projected_total=wp.projected_total,
            model_version=wp.model_version,
        ),
    )


@router.get("", response_model=list[GameRead])
def list_games(db: Session = Depends(get_db)) -> list[GameRead]:
    games = db.scalars(select(Game).order_by(Game.tipoff_at)).all()
    return [_attach_prediction(g) for g in games]


@router.get("/upcoming", response_model=list[GameRead])
def upcoming_games(db: Session = Depends(get_db)) -> list[GameRead]:
    stmt = (
        select(Game)
        .where(Game.status == "scheduled")
        .order_by(Game.tipoff_at)
    )
    return [_attach_prediction(g) for g in db.scalars(stmt).all()]


@router.get("/{game_id}", response_model=GameRead)
def get_game_by_id(game_id: str, db: Session = Depends(get_db)) -> GameRead:
    game = db.get(Game, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="Game not found")
    return _attach_prediction(game)
