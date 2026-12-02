import pytest

from game.engine.construction import (
    building_level,
    can_upgrade,
    complete_due,
    queue_upgrade,
    upgrade_cost,
    upgrade_time,
)
from game.models.building import BuildingInstance
from game.models.resource import ResourceBalance, ResourceId
from game.models.village import Village
from game.rules.loader import load_rules

RULES = load_rules()
RICH = {res: 100000 for res in ResourceId}


def make_village(amounts: dict[ResourceId, int], buildings: list[tuple[str, int]] | None = None,
                 capacity: int = 100000) -> Village:
    resources = {
        res: ResourceBalance(amount=amounts.get(res, 0), production_per_hour=0,
                             storage_capacity=capacity)
        for res in ResourceId
    }
    return Village(
        id=1, player_id=1, name="Test", x=0, y=0, resources=resources,
        buildings=[BuildingInstance(building_id=b, level=lvl) for b, lvl in (buildings or [])],
    )


def test_valid_upgrade_completes_at_due() -> None:
    v = make_village(RICH)
    order = queue_upgrade(v, RULES, "main_building", now=0)
    assert order.target_level == 1
    assert building_level(v, "main_building") == 0
    assert complete_due(v, RULES, order.due_at - 1) == []
    assert building_level(v, "main_building") == 0
    assert complete_due(v, RULES, order.due_at) == ["main_building"]
    assert building_level(v, "main_building") == 1


def test_prerequisite_rejection() -> None:
    v = make_village(RICH)
    ok, reason = can_upgrade(v, RULES, "barracks")  # needs main_building 3 + rally_point 1
    assert not ok
    with pytest.raises(ValueError):
        queue_upgrade(v, RULES, "barracks", now=0)


def test_insufficient_resources_rejection() -> None:
    v = make_village({res: 0 for res in ResourceId})
    with pytest.raises(ValueError):
        queue_upgrade(v, RULES, "main_building", now=0)


def test_queue_busy_rejection() -> None:
    v = make_village(RICH)
    queue_upgrade(v, RULES, "main_building", now=0)
    with pytest.raises(ValueError):
        queue_upgrade(v, RULES, "warehouse", now=0)


def test_cost_deducted_once() -> None:
    v = make_village(RICH)
    cost = upgrade_cost(v, RULES, "main_building")
    before = v.resources[ResourceId.wood].amount
    queue_upgrade(v, RULES, "main_building", now=0)
    assert v.resources[ResourceId.wood].amount == before - cost.wood
    # No further deduction on completion.
    complete_due(v, RULES, 10_000_000)
    assert v.resources[ResourceId.wood].amount == before - cost.wood


def test_complete_due_idempotent() -> None:
    v = make_village(RICH)
    order = queue_upgrade(v, RULES, "main_building", now=0)
    assert complete_due(v, RULES, order.due_at) == ["main_building"]
    assert complete_due(v, RULES, order.due_at) == []
    assert building_level(v, "main_building") == 1


def test_main_building_reduces_time() -> None:
    v0 = make_village(RICH)
    t0 = upgrade_time(v0, RULES, "warehouse")
    v3 = make_village(RICH, buildings=[("main_building", 3)])
    t3 = upgrade_time(v3, RULES, "warehouse")
    assert t3 < t0