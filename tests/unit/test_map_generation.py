from game.rules.loader import load_rules
from game.world_factory import WorldConfig, create_world


def test_map_dimensions_and_tiles() -> None:
    rules = load_rules()
    world = create_world(1, rules, WorldConfig(width=20, height=20, ai_players=0))
    assert world.map.width == 20
    assert world.map.height == 20
    assert len(world.map.tiles) == 400
    tile = world.map.tile_at(0, 0)
    assert tile.x == 0 and tile.y == 0


def test_map_generation_is_deterministic() -> None:
    rules = load_rules()
    a = create_world(42, rules, WorldConfig(ai_players=0))
    b = create_world(42, rules, WorldConfig(ai_players=0))
    assert a.map == b.map


def test_different_seeds_differ() -> None:
    rules = load_rules()
    a = create_world(1, rules, WorldConfig(ai_players=0))
    b = create_world(2, rules, WorldConfig(ai_players=0))
    assert a.map != b.map