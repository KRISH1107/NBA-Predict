from pydantic import BaseModel, ConfigDict


class PlayerRead(BaseModel):
    id: str
    team_id: str
    name: str
    position: str

    model_config = ConfigDict(from_attributes=True)


class PlayerProjectionRead(BaseModel):
    player_id: str
    points: float
    rebounds: float
    assists: float
    model_version: str

    model_config = ConfigDict(protected_namespaces=())
