# Architecture

Placeholder. The engine is authoritative and deterministic; only validated engine
commands may change game state. See `TRAVIAN_LOCAL_PVP_PLAN.md` §4 for the target
architecture (Launcher → Web Client → FastAPI → Engine / AI / Event Log → SQLite).