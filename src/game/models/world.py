"""World domain model."""

from pydantic import BaseModel, Field

from game.models.map import Map
from game.models.player import Player
from game.models.village import Village


class World(BaseModel):
    id: int
    seed: int
    speed: str
    map: Map
    players: list[Player] = Field(default_factory=list)
    villages: list[Village] = Field(default_factory=list)