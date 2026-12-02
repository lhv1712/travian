"""Load and validate game rules from config JSON files."""

import json
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel

from game.models.building import BuildingDefinition
from game.models.economy import EconomyRules
from game.models.game_speed import GameSpeed
from game.models.resource import ResourceDefinition
from game.models.troop import UnitDefinition

DEFAULT_CONFIG_DIR = Path(__file__).resolve().parents[3] / "config"


class RulesBundle(BaseModel):
    resources: list[ResourceDefinition]
    buildings: dict[str, BuildingDefinition]
    troops: dict[str, UnitDefinition]
    game_speed: GameSpeed
    economy: EconomyRules

    def building(self, building_id: str) -> BuildingDefinition:
        return self.buildings[building_id]

    def unit(self, unit_id: str) -> UnitDefinition:
        return self.troops[unit_id]


def _read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=4)
def _load_cached(config_dir: str) -> RulesBundle:
    base = Path(config_dir)
    resources_raw = _read_json(base / "resources.json")
    buildings_raw = _read_json(base / "buildings.json")
    troops_raw = _read_json(base / "troops.json")
    speed_raw = _read_json(base / "game_speed.json")
    economy_raw = _read_json(base / "economy.json")

    resources = [ResourceDefinition.model_validate(item) for item in resources_raw["resources"]]
    buildings = {
        item["id"]: BuildingDefinition.model_validate(item) for item in buildings_raw["buildings"]
    }
    troops = {item["id"]: UnitDefinition.model_validate(item) for item in troops_raw["units"]}
    game_speed = GameSpeed.model_validate(speed_raw)
    economy = EconomyRules.model_validate(economy_raw)

    return RulesBundle(
        resources=resources,
        buildings=buildings,
        troops=troops,
        game_speed=game_speed,
        economy=economy,
    )


def load_rules(config_dir: str | Path = DEFAULT_CONFIG_DIR) -> RulesBundle:
    """Load and validate the rules bundle from ``config_dir`` (cached per path)."""
    return _load_cached(str(Path(config_dir).resolve()))