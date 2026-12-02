"""Village domain models."""

from pydantic import BaseModel, Field

from game.models.building import BuildingInstance
from game.models.construction import ConstructionOrder
from game.models.resource import ResourceBalance, ResourceId
from game.models.troop import TroopBalance


class Village(BaseModel):
    id: int
    player_id: int
    name: str
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    resources: dict[ResourceId, ResourceBalance] = Field(default_factory=dict)
    buildings: list[BuildingInstance] = Field(default_factory=list)
    troops: TroopBalance = Field(default_factory=TroopBalance)
    construction_queue: list[ConstructionOrder] = Field(default_factory=list)
    last_update: int = Field(default=0, ge=0)
    starving: bool = False