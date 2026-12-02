"""Map domain models."""

from enum import StrEnum

from pydantic import BaseModel, Field

from game.models.resource import ResourceId


class Terrain(StrEnum):
    plain = "plain"
    forest = "forest"
    mountain = "mountain"
    oasis = "oasis"
    water = "water"


class Tile(BaseModel):
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    terrain: Terrain
    resource: ResourceId | None = None
    village_id: int | None = None

    @property
    def is_settled(self) -> bool:
        return self.village_id is not None


class Map(BaseModel):
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    tiles: list[Tile]

    def tile_at(self, x: int, y: int) -> Tile:
        for tile in self.tiles:
            if tile.x == x and tile.y == y:
                return tile
        raise KeyError(f"No tile at ({x}, {y})")