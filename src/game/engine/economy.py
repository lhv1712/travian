"""Resource economy: population, upkeep, storage, and elapsed-time accrual.

All functions take an explicit ``now`` (integer simulated seconds) and mutate the
given ``Village`` in place. No global clock, no persistence (Phase 3).
"""

from game.models.building import BuildingInstance
from game.models.resource import ResourceId
from game.models.village import Village
from game.rules.loader import RulesBundle


def _building_level(village: Village, building_id: str) -> int:
    for building in village.buildings:
        if building.building_id == building_id:
            return building.level
    return 0


def _set_building_level(village: Village, building_id: str, level: int) -> None:
    for building in village.buildings:
        if building.building_id == building_id:
            building.level = level
            return
    village.buildings.append(BuildingInstance(building_id=building_id, level=level))


def population(village: Village) -> int:
    """Population = sum of building levels (resource fields not tracked per village yet)."""
    return sum(building.level for building in village.buildings)


def troop_upkeep(village: Village, rules: RulesBundle) -> int:
    """Total crop upkeep per hour from troops."""
    total = 0
    for unit_id, count in village.troops.counts.items():
        total += rules.unit(unit_id).crop_upkeep * count
    return total


def storage_capacity(village: Village, rules: RulesBundle, resource: ResourceId) -> int:
    """Current storage cap for ``resource`` including warehouse/granary effects."""
    base = village.resources[resource].storage_capacity
    if resource == ResourceId.crop:
        granary = _building_level(village, "granary")
        per_level = rules.building("granary").effects.get("crop_storage_per_level", 0)
        return base + round(granary * per_level)
    warehouse = _building_level(village, "warehouse")
    per_level = rules.building("warehouse").effects.get("storage_per_level", 0)
    return base + round(warehouse * per_level)


def production_per_hour(village: Village, rules: RulesBundle, resource: ResourceId) -> int:
    """Base production per hour for ``resource`` (crop net handled in ``accrue``)."""
    for definition in rules.resources:
        if definition.id == resource:
            return definition.base_production_per_hour
    return 0


def crop_net_per_hour(village: Village, rules: RulesBundle) -> int:
    production = production_per_hour(village, rules, ResourceId.crop)
    pop_factor = rules.economy.population_crop_per_hour
    return production - population(village) * pop_factor - troop_upkeep(village, rules)


def accrue(village: Village, rules: RulesBundle, now: int) -> None:
    """Accrue resources from ``village.last_update`` to ``now`` (single shot, integer)."""
    elapsed = now - village.last_update
    if elapsed <= 0:
        village.last_update = max(village.last_update, now)
        return

    crop_net = crop_net_per_hour(village, rules)
    for resource in ResourceId:
        balance = village.resources[resource]
        net_per_hour = crop_net if resource == ResourceId.crop else production_per_hour(
            village, rules, resource
        )
        delta = net_per_hour * elapsed // 3600
        new_amount = balance.amount + delta
        if new_amount < 0:
            new_amount = 0
            if resource == ResourceId.crop and rules.economy.starvation_flag and crop_net < 0:
                village.starving = True
        balance.amount = min(storage_capacity(village, rules, resource), new_amount)

    village.last_update = now