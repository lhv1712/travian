# Game Rules

Authoritative game rules live as data in `config/` (see `config/README.md` for the
schema and attribution). The first implementation is a configurable,
Travian-inspired ruleset — numeric reference values, not verified official formula
parity (`verified: false`).

- `resources.json` — resource ids and base production.
- `game_speed.json` — speed multipliers.
- `buildings.json` — building cost/time tables, prerequisites, effects.
- `troops.json` — unit stats and costs.

See `TRAVIAN_LOCAL_PVP_PLAN.md` §6–§10 for planned rules.

## Economy (Phase 2)

- Resources accrue by elapsed time (integer, single shot from `last_update`):
  `amount = min(cap, amount + net_per_hour * elapsed // 3600)`.
- Crop net = production − population × `population_crop_per_hour` − troop upkeep.
  Crop clamps at 0 and sets `starving` when net is negative; other resources are
  never corrupted by negative crop.
- Storage caps: base + warehouse (wood/clay/iron) / granary (crop) per-level effects.

## Construction (Phase 2)

- One concurrent construction per village. Cost is deducted once when the order is
  accepted; prerequisites, max level, resources, and queue capacity are validated.
- Completion is applied at `due_at` and is idempotent (finished orders are removed).