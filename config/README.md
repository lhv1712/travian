# config/ — Game rules data

All game balance lives here as data, not in code (plan §2.3, §22).

## Attribution / IP boundary

Numeric balance values are referenced from the **Travian: Legends Help Center**
(https://support.travian.com/en) as a gameplay reference only. This project stores
**numeric facts only** (costs, times, production, unit statistics, prerequisites) in
its own original schema and file layout. No site prose, images, rendered tables, or
branding are copied. Travian is a trademark of its respective owner; this is an
independent, original implementation.

Each file carries `_source` (URL) and `verified` (parity status). Values marked
`verified: false` are Travian-inspired starting values, configurable, and not yet
checked for official formula parity (plan §5, §9.3). Full balance tuning happens in
Phase 10 via automated simulation.

## Files

- `resources.json` — wood/clay/iron/crop ids and base production.
- `game_speed.json` — speed multipliers (x1/x2/x3) and default.
- `buildings.json` — building definitions: cost/time tables (base × multiplier^(level-1)),
  prerequisites, max level, effect description.
- `troops.json` — unit definitions: class, attack, defenses, speed, capacity, upkeep,
  cost, time, special capabilities.