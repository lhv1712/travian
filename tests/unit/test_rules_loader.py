import json
import shutil

import pytest
from pydantic import ValidationError

from game.rules.loader import DEFAULT_CONFIG_DIR, load_rules


def test_load_rules_bundle() -> None:
    rules = load_rules()
    assert {r.id.value for r in rules.resources} == {"wood", "clay", "iron", "crop"}
    assert len(rules.buildings) >= 6
    assert len(rules.troops) >= 5
    assert rules.game_speed.multiplier("x2") == 2
    assert rules.building("barracks").max_level >= 1
    assert rules.unit("cavalry").speed > 0


def test_load_rules_rejects_invalid(tmp_path) -> None:
    config_dir = tmp_path / "config"
    shutil.copytree(DEFAULT_CONFIG_DIR, config_dir)

    buildings_path = config_dir / "buildings.json"
    data = json.loads(buildings_path.read_text(encoding="utf-8"))
    data["buildings"][0]["cost_multiplier"] = 1.0  # violates gt=1
    buildings_path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(ValidationError):
        load_rules(config_dir)