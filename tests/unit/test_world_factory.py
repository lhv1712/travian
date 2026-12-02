from game.rules.loader import load_rules
from game.world_factory import WorldConfig, create_world


def test_world_has_human_and_ai() -> None:
    rules = load_rules()
    world = create_world(7, rules, WorldConfig(ai_players=20))
    assert len(world.players) == 21
    human = [p for p in world.players if not p.is_ai]
    assert len(human) == 1


def test_villages_on_distinct_valid_tiles() -> None:
    rules = load_rules()
    world = create_world(7, rules, WorldConfig(ai_players=20))
    coords = [(v.x, v.y) for v in world.villages]
    assert len(coords) == len(set(coords)) == 21
    for v in world.villages:
        tile = world.map.tile_at(v.x, v.y)
        assert tile.village_id == v.id
        assert tile.terrain.value != "water"


def test_world_is_reproducible() -> None:
    rules = load_rules()
    a = create_world(99, rules, WorldConfig(ai_players=5))
    b = create_world(99, rules, WorldConfig(ai_players=5))
    assert a == b