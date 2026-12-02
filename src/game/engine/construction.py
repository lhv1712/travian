"""Building construction: cost, prerequisites, queue, and completion.

One concurrent construction per village (MVP). Completion is driven by an explicit
``now``; ``complete_due`` removes finished orders so it is idempotent.
"""

from game.models.building import BuildingCost
from game.models.construction import ConstructionOrder
from game.models.resource import ResourceId
from game.models.village import Village
from game.rules.loader import RulesBundle


def building_level(village: Village, building_id: str) -> int:
    for building in village.buildings:
        if building.building_id == building_id:
            return building.level
    return 0


def _set_building_level(village: Village, building_id: str, level: int) -> None:
    for building in village.buildings:
        if building.building_id == building_id:
            building.level = level
            return
    from game.models.building import BuildingInstance

    village.buildings.append(BuildingInstance(building_id=building_id, level=level))


def next_level(village: Village, building_id: str) -> int:
    return building_level(village, building_id) + 1


def upgrade_cost(village: Village, rules: RulesBundle, building_id: str) -> BuildingCost:
    return rules.building(building_id).cost_for_level(next_level(village, building_id))


def upgrade_time(village: Village, rules: RulesBundle, building_id: str) -> int:
    definition = rules.building(building_id)
    base = definition.time_for_level(next_level(village, building_id))
    main_level = building_level(village, "main_building")
    reduction = main_level * rules.building("main_building").effects.get(
        "build_time_reduction_per_level", 0
    )
    factor = max(0.0, 1.0 - reduction)
    return max(1, round(base * factor))


def _has_resources(village: Village, cost: BuildingCost) -> bool:
    return (
        village.resources[ResourceId.wood].amount >= cost.wood
        and village.resources[ResourceId.clay].amount >= cost.clay
        and village.resources[ResourceId.iron].amount >= cost.iron
        and village.resources[ResourceId.crop].amount >= cost.crop
    )


def _deduct(village: Village, cost: BuildingCost) -> None:
    village.resources[ResourceId.wood].amount -= cost.wood
    village.resources[ResourceId.clay].amount -= cost.clay
    village.resources[ResourceId.iron].amount -= cost.iron
    village.resources[ResourceId.crop].amount -= cost.crop


def can_upgrade(village: Village, rules: RulesBundle, building_id: str) -> tuple[bool, str]:
    if village.construction_queue:
        return False, "construction queue busy"
    definition = rules.buildings.get(building_id)
    if definition is None:
        return False, "unknown building"
    level = building_level(village, building_id)
    if level >= definition.max_level:
        return False, "already at max level"
    for prerequisite, required in definition.prerequisites.items():
        if building_level(village, prerequisite) < required:
            return False, f"requires {prerequisite} level {required}"
    if not _has_resources(village, upgrade_cost(village, rules, building_id)):
        return False, "insufficient resources"
    return True, ""


def queue_upgrade(
    village: Village, rules: RulesBundle, building_id: str, now: int
) -> ConstructionOrder:
    ok, reason = can_upgrade(village, rules, building_id)
    if not ok:
        raise ValueError(reason)
    cost = upgrade_cost(village, rules, building_id)
    _deduct(village, cost)
    order = ConstructionOrder(
        building_id=building_id,
        target_level=next_level(village, building_id),
        start_at=now,
        due_at=now + upgrade_time(village, rules, building_id),
    )
    village.construction_queue.append(order)
    return order


def complete_due(village: Village, rules: RulesBundle, now: int) -> list[str]:
    """Apply all completions with ``due_at <= now``; returns completed building ids."""
    completed: list[str] = []
    remaining: list[ConstructionOrder] = []
    for order in village.construction_queue:
        if order.due_at <= now:
            _set_building_level(village, order.building_id, order.target_level)
            completed.append(order.building_id)
        else:
            remaining.append(order)
    village.construction_queue = remaining
    return completed