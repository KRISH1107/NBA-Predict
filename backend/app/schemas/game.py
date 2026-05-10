from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GamePredictionRead(BaseModel):
    home_win_prob: float
    away_win_prob: float
    projected_spread: float
    projected_total: float
    model_version: str

    model_config = ConfigDict(protected_namespaces=())


class GameRead(BaseModel):
    id: str
    home_team_id: str
    away_team_id: str
    tipoff_at: datetime
    status: str
    prediction: GamePredictionRead | None = None

    model_config = ConfigDict(from_attributes=True)
