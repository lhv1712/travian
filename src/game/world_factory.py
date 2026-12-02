"""Deterministic seeded world creation (Phase 1)."""

import random

from pydantic import BaseModel, Field

from game.models.map import Map, Terrain, Tile
from game.models.player import Player
from game.models.resource import ResourceBalance, ResourceId
from game.models.village import Village
from game.models.world import World
from game.rules.loader import RulesBundle

_TERRAIN_BY_WEIGHT = (
    (Terrain.plain, 60),
    (Terrain.forest, 20),
    (Terrain.mountain, 10),
    (Terrain.oasis, 5),
    (Terrain.water, 5),
)
_RESOURCE_POOL = [ResourceId.wood, ResourceId.clay, ResourceId.iron, ResourceId.crop]


class WorldConfig(BaseModel):
    width: int = Field(default=20, gt=0)
    height: int = Field(default=20, gt=0)
    ai_players: int = Field(default=20, ge=0)
    storage_capacity: int = Field(default=800, ge=0)


def _pick_terrain(rng: random.Random) -> Terrain:
    total = sum(weight for _, weight in _TERRAIN_BY_WEIGHT)
    roll = rng.uniform(0, total)
    upto = 0.0
    for terrain, weight in _TERRAIN_BY_WEIGHT:
        upto += weight
        if roll <= upto:
            return terrain
    return Terrain.plain


def _generate_map(rng: random.Random, width: int, height: int) -> Map:
    tiles: list[Tile] = []
    for y in range(height):
        for x in range(width):
            terrain = _pick_terrain(rng)
            resource = rng.choice(_RESOURCE_POOL) if terrain != Terrain.water else None
            tiles.append(Tile(x=x, y=y, terrain=terrain, resource=resource))
    return Map(width=width, height=height, tiles=tiles)


def _initial_resources(rules: RulesBundle, capacity: int) -> dict[ResourceId, ResourceBalance]:
    balances: dict[ResourceId, ResourceBalance] = {}
    for definition in rules.resources:
        balances[definition.id] = ResourceBalance(
            amount=0,
            production_per_hour=definition.base_production_per_hour,
            storage_capacity=capacity,
        )
    return balances


def _place_villages(
    rng: random.Random,
    world_map: Map,
    players: list[Player],
    rules: RulesBundle,
    config: WorldConfig,
) -> list[Village]:
    candidates = [
        tile
        for tile in world_map.tiles
        if tile.terrain != Terrain.water and tile.village_id is None
    ]
    rng.shuffle(candidates)

    villages: list[Village] = []
    next_village_id = 1
    for player in players:
        if not candidates:
            break
        tile = candidates.pop()
        tile.village_id = next_village_id
        villages.append(
            Village(
                id=next_village_id,
                player_id=player.id,
                name=f"{player.name}'s Village",
                x=tile.x,
                y=tile.y,
                resources=_initial_resources(rules, config.storage_capacity),
            )
        )
        next_village_id += 1
    return villages


def create_world(seed: int, rules: RulesBundle, config: WorldConfig | None = None) -> World:
    """Create a deterministic world: 1 human + ``config.ai_players`` AI villages."""
    config = config or WorldConfig()
    rng = random.Random(seed)

    world_map = _generate_map(rng, config.width, config.height)

    players: list[Player] = [Player(id=1, name="Human", is_ai=False)]
    for index in range(config.ai_players):
        players.append(Player(id=index + 2, name=f"AI-{index + 1}", is_ai=True, profile="CASUAL"))

    villages = _place_villages(rng, world_map, players, rules, config)

    return World(
        id=1,
        seed=seed,
        speed=rules.game_speed.default_speed,
        map=world_map,
        players=players,
        villages=villages,
    )