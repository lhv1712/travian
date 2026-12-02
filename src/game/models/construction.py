"""Construction queue domain models."""

from pydantic import BaseModel, Field


class ConstructionOrder(BaseModel):
    building_id: str
    target_level: int = Field(ge=1)
    start_at: int = Field(ge=0)
    due_at: int = Field(ge=0)