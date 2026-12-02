"""Troop domain models."""

from enum import StrEnum

from pydantic import BaseModel, Field


class UnitClass(StrEnum):
    infantry = "infantry"
    cavalry = "cavalry"
    scout = "scout"
    siege = "siege"
    conquest = "conquest"


class UnitCost(BaseModel):
    wood: int = Field(ge=0)
    clay: int = Field(ge=0)
    iron: int = Field(ge=0)
    crop: int = Field(ge=0)


class UnitDefinition(BaseModel):
    """Static rule data for a unit type."""

    id: str
    name: str
    unit_class: UnitClass = Field(alias="class")
    attack: int = Field(ge=0)
    defense_infantry: int = Field(ge=0)
    defense_cavalry: int = Field(ge=0)
    speed: int = Field(gt=0)
    carrying_capacity: int = Field(ge=0)
    crop_upkeep: int = Field(ge=0)
    cost: UnitCost
    time_seconds: int = Field(ge=0)
    special: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class TroopBalance(BaseModel):
    """Unit counts keyed by unit id."""

    counts: dict[str, int] = Field(default_factory=dict)

    def total(self) -> int:
        return sum(self.counts.values())