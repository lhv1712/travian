"""Economy rule models."""

from pydantic import BaseModel, Field


class EconomyRules(BaseModel):
    population_crop_per_hour: int = Field(default=1, ge=0)
    starvation_flag: bool = True