"""Create a seeded world and print a summary.

Usage:
    python scripts/create_world.py --seed 1 --ai 5
"""

import argparse

from game.rules.loader import load_rules
from game.world_factory import WorldConfig, create_world


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a seeded Travian-like world.")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--ai", type=int, default=20)
    parser.add_argument("--width", type=int, default=20)
    parser.add_argument("--height", type=int, default=20)
    args = parser.parse_args()

    rules = load_rules()
    config = WorldConfig(width=args.width, height=args.height, ai_players=args.ai)
    world = create_world(args.seed, rules, config)

    human = [v for v in world.villages if v.player_id == 1]
    print(f"World seed={world.seed} speed={world.speed} map={world.map.width}x{world.map.height}")
    print(f"Players: {len(world.players)} (1 human + {config.ai_players} AI)")
    print(f"Villages placed: {len(world.villages)}")
    if human:
        v = human[0]
        print(f"Human village at ({v.x}, {v.y})")


if __name__ == "__main__":
    main()