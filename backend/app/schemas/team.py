from pydantic import BaseModel, ConfigDict


class TeamRead(BaseModel):
    id: str
    abbr: str
    name: str
    conference: str

    model_config = ConfigDict(from_attributes=True)
