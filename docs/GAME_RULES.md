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