# Implementation Status

## Phase 0 — Repository and project skeleton ✅ (current)

- Repository initialized (git, branch `main`).
- Project structure created per plan §22 (adapted to repo root `D:\travian`).
- `pyproject.toml`: Python 3.11+, FastAPI, Uvicorn, SQLAlchemy, Pydantic;
  dev extras: pytest, httpx, ruff. Ruff + pytest configured.
- `src/game/main.py`: FastAPI app with `GET /health`.
- `tests/unit/test_health.py`: health endpoint test.
- `README.md`, `.gitignore`, `.python-version`, docs placeholders.
- Deliverable: app starts (`uvicorn game.main:app --app-dir src`) and `pytest` runs.

## Phase 1 — Rules data and core models ✅ (current)

- `config/` JSON rules: `resources.json`, `game_speed.json`, `buildings.json`
  (~8 buildings with cost/time tables, prerequisites, effects), `troops.json`
  (~6 units: infantry/cavalry/scout/siege/conquest). Numeric Travian-reference
  values, original schema, `verified: false` (see `config/README.md`).
- Pydantic v2 domain models in `src/game/models/` (resource, building, troop, map,
  player, village, world, game_speed).
- `src/game/rules/loader.py`: `load_rules()` validates config into a `RulesBundle`.
- `src/game/world_factory.py`: `create_world(seed, rules, config)` builds a
  deterministic seeded 20×20 world with 1 human + N AI villages.
- `scripts/create_world.py`: CLI summary.
- Tests: rules loader (+invalid rejection), models, map generation determinism,
  world factory reproducibility.
- Deliverable: load rules + create a seeded world (in-memory). No DB/economy/combat.

## Phase 2 — Economy and construction ✅ (current)

- `config/economy.json` (population crop factor, starvation flag); `buildings.json`
  gained numeric `effects` (warehouse/granary storage, main-building time reduction).
- Models extended: `BuildingDefinition.effects`, `BuildingInstance.slot`,
  new `ConstructionOrder`, `Village.last_update/starving/construction_queue`,
  `EconomyRules` loaded into `RulesBundle`.
- `engine/economy.py`: population, troop upkeep, storage capacity (warehouse/granary),
  single-shot integer accrual from `last_update`, crop net + clamp-at-0 starving flag.
- `engine/construction.py`: cost/time (main-building reduction), prerequisite +
  resource + queue validation, cost deducted once, `complete_due` idempotent.
- Tests: accrual/cap/no-drift/starvation/capacity; construction completion, rejections,
  single deduction, idempotency, time reduction.
- Deliverable: economy + building progression tests. In-memory only (no DB/clock).

## Next — Phase 3: World clock and event queue

Persistent event queue, simulated time/speed, offline catch-up, idempotent event
processing. Deliverable: construction completes correctly after restart.