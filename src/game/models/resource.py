"""Resource domain models."""

from enum import StrEnum

from pydantic import BaseModel, Field


class ResourceId(StrEnum):
    wood = "wood"
    clay = "clay"
    iron = "iron"
    crop = "crop"


class ResourceDefinition(BaseModel):
    """Static rule data for a resource type."""

    id: ResourceId
    name: str
    base_production_per_hour: int = Field(ge=0)


class ResourceBalance(BaseModel):
    """Current stored amount and production for one resource in a village."""

    amount: int = Field(ge=0)
    production_per_hour: int = Field(ge=0)
    storage_capacity: int = Field(ge=0)


class ResourceField(BaseModel):
    """A resource field tile outside the village walls."""

    resource: ResourceId
    level: int = Field(ge=0)