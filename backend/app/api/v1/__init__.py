from fastapi import APIRouter

from app.api.v1 import games, players, predictions, teams

api_router = APIRouter()
api_router.include_router(teams.router, prefix="/teams", tags=["teams"])
api_router.include_router(players.router, prefix="/players", tags=["players"])
api_router.include_router(games.router, prefix="/games", tags=["games"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
