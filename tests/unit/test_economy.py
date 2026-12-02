from game.engine.economy import accrue, crop_net_per_hour, storage_capacity, troop_upkeep
from game.models.building import BuildingInstance
from game.models.resource import ResourceBalance, ResourceId
from game.models.troop import TroopBalance
from game.models.village import Village
from game.rules.loader import load_rules

RULES = load_rules()


def make_village(amounts: dict[ResourceId, int], buildings: list[tuple[str, int]] | None = None,
                 troops: dict[str, int] | None = None, capacity: int = 800) -> Village:
    resources = {
        res: ResourceBalance(amount=amounts.get(res, 0), production_per_hour=0,
                             storage_capacity=capacity)
        for res in ResourceId
    }
    return Village(
        id=1, player_id=1, name="Test", x=0, y=0, resources=resources,
        buildings=[BuildingInstance(building_id=b, level=lvl) for b, lvl in (buildings or [])],
        troops=TroopBalance(counts=troops or {}),
    )


def test_accrual_over_elapsed() -> None:
    v = make_village({ResourceId.wood: 0})
    accrue(v, RULES, 3600)
    assert v.resources[ResourceId.wood].amount == 100  # 100/h base
    assert v.last_update == 3600


def test_storage_cap_enforced() -> None:
    v = make_village({ResourceId.wood: 790})
    accrue(v, RULES, 3600 * 10)
    assert v.resources[ResourceId.wood].amount == 800  # capped at base capacity


def test_single_shot_no_drift() -> None:
    a = make_village({ResourceId.wood: 0})
    accrue(a, RULES, 1800)
    accrue(a, RULES, 3600)
    b = make_village({ResourceId.wood: 0})
    accrue(b, RULES, 3600)
    assert a.resources[ResourceId.wood].amount == b.resources[ResourceId.wood].amount


def test_crop_net_and_starvation() -> None:
    # High population (levels) + upkeep make crop net negative; crop empty -> starving.
    v = make_village(
        {ResourceId.crop: 0, ResourceId.wood: 0},
        buildings=[("main_building", 10)],
        troops={"infantry": 60},
    )
    assert crop_net_per_hour(v, RULES) < 0
    assert troop_upkeep(v, RULES) == 60
    accrue(v, RULES, 3600)
    assert v.resources[ResourceId.crop].amount == 0
    assert v.starving is True
    # Other resources still accrue and are not corrupted.
    assert v.resources[ResourceId.wood].amount == 100


def test_storage_capacity_grows_with_warehouse_and_granary() -> None:
    base = make_village({})
    assert storage_capacity(base, RULES, ResourceId.wood) == 800
    assert storage_capacity(base, RULES, ResourceId.crop) == 800
    upgraded = make_village({}, buildings=[("warehouse", 2), ("granary", 3)])
    assert storage_capacity(upgraded, RULES, ResourceId.wood) == 800 + 2 * 400
    assert storage_capacity(upgraded, RULES, ResourceId.crop) == 800 + 3 * 400