from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.ml_client.predictor import predictor
from app.models import Game

router = APIRouter()


@router.get("/game/{game_id}")
def predict_game(game_id: str, db: Session = Depends(get_db)) -> dict:
    game = db.get(Game, game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="Game not found")
    wp = predictor.win_probability(game.home_team_id, game.away_team_id)
    return {
        "game_id": game.id,
        "home_team_id": wp.home_team_id,
        "away_team_id": wp.away_team_id,
        "home_win_prob": wp.home_win_prob,
        "away_win_prob": wp.away_win_prob,
        "projected_spread": wp.projected_spread,
        "projected_total": wp.projected_total,
        "model_version": wp.model_version,
    }
