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

## Next — Phase 1: Rules data and core models

Define resources, buildings, troops, map tiles, players, villages. Store rules in
config files (JSON). Add validation. Deliverable: load rules and create a seeded world.