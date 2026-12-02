"""Game speed rule models."""

from pydantic import BaseModel, Field


class SpeedDefinition(BaseModel):
    id: str
    multiplier: int = Field(gt=0)


class GameSpeed(BaseModel):
    default_speed: str
    speeds: list[SpeedDefinition]

    def multiplier(self, speed_id: str | None = None) -> int:
        target = speed_id or self.default_speed
        for speed in self.speeds:
            if speed.id == target:
                return speed.multiplier
        raise KeyError(f"Unknown speed id: {target}")