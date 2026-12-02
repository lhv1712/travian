"""Player domain models."""

from pydantic import BaseModel


class Player(BaseModel):
    id: int
    name: str
    is_ai: bool = False
    profile: str | None = None