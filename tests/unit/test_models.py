from game.models.building import BuildingCost, BuildingDefinition
from game.models.troop import TroopBalance, UnitClass, UnitDefinition


def _building() -> BuildingDefinition:
    return BuildingDefinition(
        id="main_building",
        name="Main Building",
        category="infrastructure",
        max_level=20,
        base_cost=BuildingCost(wood=70, clay=40, iron=70, crop=50),
        cost_multiplier=1.5,
        base_time_seconds=120,
        time_multiplier=1.28,
    )


def test_cost_and_time_scale_with_level() -> None:
    b = _building()
    lvl1 = b.cost_for_level(1)
    lvl3 = b.cost_for_level(3)
    assert lvl1.wood == 70
    assert lvl3.wood > lvl1.wood
    assert b.time_for_level(3) > b.time_for_level(1)


def test_unit_class_alias() -> None:
    unit = UnitDefinition(
        id="cavalry",
        name="Cavalry",
        **{
            "class": "cavalry",
            "attack": 60,
            "defense_infantry": 30,
            "defense_cavalry": 40,
            "speed": 14,
            "carrying_capacity": 80,
            "crop_upkeep": 2,
            "cost": {"wood": 160, "clay": 100, "iron": 50, "crop": 80},
            "time_seconds": 240,
        },
    )
    assert unit.unit_class is UnitClass.cavalry


def test_troop_balance_total() -> None:
    balance = TroopBalance(counts={"infantry": 10, "scout": 2})
    assert balance.total() == 12