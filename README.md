# travian-local

Local-only strategy game inspired by the core gameplay loop of Travian: village
economy, construction, troop training, scouting, raiding, combat, expansion,
alliances, and an endgame race against simulated AI players.

This is original code and data. Travian is used only as a gameplay reference,
not as a source for copyrighted assets, text, branding, or server code.

See `TRAVIAN_LOCAL_PVP_PLAN.md` for the full implementation plan and
`docs/IMPLEMENTATION_STATUS.md` for current progress.

## Requirements

- Python 3.11+
- Windows (primary target), PowerShell

## Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Run

```powershell
uvicorn game.main:app --app-dir src --reload
```

Then open http://127.0.0.1:8000/health — should return `{"status":"ok"}`.

## Test & lint

```powershell
ruff check .
pytest
```

## Project layout

```
src/game/     FastAPI app and (future) engine, AI, events
config/       Game rules data (added in Phase 1)
docs/         Design and status docs
tests/        unit / integration / simulation tests
scripts/      World creation and simulation helpers
```

## Status

Phase 0 (repository and project skeleton) — see `docs/IMPLEMENTATION_STATUS.md`.