"""Building domain models."""

from pydantic import BaseModel, Field


class BuildingCost(BaseModel):
    wood: int = Field(ge=0)
    clay: int = Field(ge=0)
    iron: int = Field(ge=0)
    crop: int = Field(ge=0)


class BuildingDefinition(BaseModel):
    """Static rule data for a building type."""

    id: str
    name: str
    category: str
    max_level: int = Field(ge=1)
    base_cost: BuildingCost
    cost_multiplier: float = Field(gt=1)
    base_time_seconds: int = Field(ge=0)
    time_multiplier: float = Field(gt=1)
    prerequisites: dict[str, int] = Field(default_factory=dict)
    effect: str = ""
    effects: dict[str, float] = Field(default_factory=dict)

    def cost_for_level(self, target_level: int) -> BuildingCost:
        """Cost to reach ``target_level`` (build/upgrade) using base*mult^(level-1)."""
        factor = self.cost_multiplier ** (target_level - 1)
        return BuildingCost(
            wood=round(self.base_cost.wood * factor),
            clay=round(self.base_cost.clay * factor),
            iron=round(self.base_cost.iron * factor),
            crop=round(self.base_cost.crop * factor),
        )

    def time_for_level(self, target_level: int) -> int:
        """Construction time in seconds to reach ``target_level``."""
        factor = self.time_multiplier ** (target_level - 1)
        return round(self.base_time_seconds * factor)


class BuildingInstance(BaseModel):
    """A building placed in a village."""

    building_id: str
    level: int = Field(ge=0)
    slot: int | None = None