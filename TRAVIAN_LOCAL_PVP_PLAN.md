# Travian-like Local PvP Simulation — Kilo Code Agent Implementation Plan

> **Project goal:** Build a local-only strategy game inspired by the core gameplay loop of Travian: village economy, construction, troop training, scouting, raiding, combat, expansion, alliances, and an endgame race. The player competes against simulated AI players to create the feeling of an online PvP world.
>
> **Important:** Implement original code and data. Use Travian as a gameplay reference, not as a source for copyrighted assets, text, branding, or proprietary server code. Exact official combat formulas and balance values must be researched/verified separately before claiming full fidelity. Start with a configurable, deterministic ruleset.

## 1. Instructions for Kilo Code

Work in small, verifiable phases. Do not attempt to implement the entire game in one pass.

For each phase:

1. Inspect the current repository and summarize its structure.
2. Create or update a short implementation checklist.
3. Implement only the current phase.
4. Add automated tests for the new behavior.
5. Run tests and report the exact command and result.
6. Update `docs/IMPLEMENTATION_STATUS.md`.
7. Do not silently change established game rules or database schemas.
8. If a requirement is ambiguous, document the assumption before implementing.
9. Prefer simple, maintainable code over premature abstractions.
10. Never let an LLM directly mutate game state or decide authoritative combat outcomes.

## 2. Product Requirements

### 2.1 Local-first

- Run entirely on the user's Windows PC.
- No account, remote server, cloud database, or internet connection required during gameplay.
- A local web client connects to a local backend.
- Save and load worlds using SQLite.
- Support pausing and resuming the local game.
- Offline progress is simulated when the game is reopened.

### 2.2 PvP-like experience

- One human player competes with AI-controlled players.
- AI players develop villages, build armies, scout, raid, defend, expand, trade/diplomatically interact, and form alliances.
- AI players use only information they could reasonably obtain in-game.
- The world maintains a history of attacks, reports, alliance changes, village founding/conquest, and major events.
- AI difficulty comes primarily from decision quality and coordination, not free resources or cheating.

### 2.3 Initial MVP scope

- World map: configurable, default 20 × 20 tiles.
- Human player: one starting village.
- AI players: configurable, default 20.
- Resources: wood, clay, iron, crop.
- Buildings: resource fields, main building, warehouse, granary, barracks, rally point, marketplace, wall, residence/administrative building, and endgame-related building as needed.
- Troops: configurable unit roster with infantry, cavalry, scout, siege, and village-conquest roles.
- Gameplay: economy, build queues, troop queues, movement, scouting, raid, full attack, combat reports, expansion, alliances, and victory condition.
- Game speed: x1 by default; configurable x2/x3 for testing.
- Save/load and offline catch-up.
- Local web UI and Windows launcher.

Keep all balance values in data/config files, not scattered across code.

## 3. Recommended Technology

- Python 3.11+ (or current stable supported version).
- FastAPI for local HTTP API.
- SQLite for persistent world state.
- SQLAlchemy or a lightweight repository layer; choose one and use consistently.
- Pydantic for API schemas and validation.
- HTML/CSS/JavaScript for the local client; use a frontend framework only if the repository already uses one or the UI complexity warrants it.
- Pytest for tests.
- Optional local LLM integration behind a provider interface. The game must remain fully playable with LLM disabled.

Do not add a large dependency unless it solves a concrete requirement.

## 4. Architecture

Keep the game engine authoritative and deterministic.

```text
Windows Launcher
  └── Local Web Client
        └── FastAPI Local Server
              ├── Game API
              ├── Game Engine
              │     ├── Economy System
              │     ├── Construction System
              │     ├── Training System
              │     ├── Movement System
              │     ├── Combat System
              │     ├── Expansion System
              │     └── World Clock / Event Queue
              ├── AI Layer
              │     ├── AI Player Planner
              │     ├── Diplomacy / Alliance AI
              │     ├── AI Game Master
              │     └── Optional Local LLM Adapter
              ├── Event Log / Reports
              └── SQLite Database
```

### 4.1 Core rule

Only validated engine commands may change authoritative game state.

AI and UI submit commands such as:

- `UpgradeBuilding`
- `TrainTroops`
- `SendRaid`
- `SendAttack`
- `SendScout`
- `FoundVillage`
- `ProposeAlliance`
- `SendReinforcements`

The engine validates ownership, costs, prerequisites, capacity, troop availability, target validity, and timing before applying a command.

The LLM may propose a structured command, but the engine must validate it exactly like any other command.

## 5. Core Game Loop

The world loop is event-driven, not a per-second loop.

Main gameplay cycle:

1. Resources accumulate.
2. Construction and troop training progress.
3. Players evaluate their economic and military state.
4. AI players choose strategic goals.
5. AI players submit legal commands.
6. Armies travel and arrive.
7. Combat resolves deterministically.
8. Loot, casualties, damage, and reports are applied.
9. Diplomacy and alliance decisions are updated.
10. The world state and event history are saved.

### 5.1 Event queue

Create a persistent event queue. Each event should include:

- `event_id`
- `world_id`
- `event_type`
- `scheduled_at`
- `payload`
- `status`
- `created_at`
- `processed_at`

Initial event types:

- `BUILDING_COMPLETED`
- `TRAINING_COMPLETED`
- `ARMY_ARRIVED`
- `ARMY_RETURNED`
- `RESOURCE_TICK` or resource accrual checkpoint
- `AI_DECISION_DUE`
- `DIPLOMACY_EXPIRES`
- `WORLD_EVENT`
- `ENDGAME_CHECK`

Events must be processed in timestamp order. Use stable tie-breaking, such as event priority then event ID, so repeated runs are reproducible.

## 6. Economy System

### 6.1 Resources

Implement:

- Wood
- Clay
- Iron
- Crop

Each village stores:

- current resource amounts
- production per hour
- storage capacity
- protected resource amount, if included
- crop production and consumption
- last resource update timestamp

### 6.2 Resource accrual

Use elapsed time rather than frame counts.

For resource `r`:

```text
new_amount = min(storage_capacity, old_amount + production_per_second * elapsed_seconds)
```

Crop net production:

```text
crop_net_per_hour = crop_production_per_hour
                    - population_consumption_per_hour
                    - troop_upkeep_per_hour
```

If crop is negative, define and test a clear starvation rule. Do not let negative crop silently corrupt other resources.

### 6.3 Economy rules

- Costs and production are configurable.
- Construction and training deduct costs when the order is accepted.
- Storage caps are enforced.
- Resource overflow is discarded unless a specific storage mechanic says otherwise.
- All calculations use consistent units, preferably integer resource units or Decimal; avoid floating-point drift.
- Add tests for caps, zero/negative production, elapsed time, and rounding.

## 7. Construction and Training

### 7.1 Building data

Each building definition should include:

- `building_id`
- display name
- max level
- cost formula or level cost table
- construction time formula or table
- prerequisites
- effects by level
- category

Building instances should store:

- village ID
- building type
- level
- slot or field position
- active upgrade, if any

### 7.2 Queues

- Support at least one construction queue per village for MVP.
- Support troop training queues.
- Queue completion is represented by scheduled events.
- Reject commands when prerequisites, queue capacity, or resources are insufficient.
- Completion events must be idempotent: processing the same event twice must not apply the upgrade twice.

## 8. Troops and Military

### 8.1 Unit definitions

Each unit type should have configurable:

- attack
- infantry defense
- cavalry defense
- movement speed
- carrying capacity
- crop upkeep
- training cost
- training time
- unit class
- special capabilities (scout, siege, conquest)

Do not hardcode unit statistics inside combat functions.

### 8.2 Army orders

Support:

- raid
- full attack
- scout
- reinforce
- return
- siege/conquest as later phases

An army order records:

- origin village
- target village
- unit composition
- mission type
- departure time
- arrival time
- return time
- status
- combat/report reference

Movement time must be calculated from map distance, slowest unit speed, world speed, and any configured modifiers.

## 9. Combat Engine

Combat must be deterministic and independently testable.

### 9.1 Combat inputs

- attacker composition
- defender composition
- unit statistics
- troop upgrades
- wall level and wall modifiers
- battle type
- applicable bonuses
- deterministic random seed only if the chosen ruleset requires randomness

### 9.2 Combat outputs

- attacker casualties by unit type
- defender casualties by unit type
- survivors
- loot
- wall/building damage
- siege results
- conquest/loyalty results if applicable
- battle report

### 9.3 Requirements

- Do not use an LLM to calculate battle results.
- Keep combat calculations in a dedicated module.
- Record all input values needed to reproduce a battle.
- Use deterministic rounding rules.
- Test edge cases: no defenders, no attackers, scouts only, wall bonus, crop starvation, full storage, and raid vs full attack.
- Build a combat simulator API so the UI and AI can preview outcomes.
- Clearly label the first implementation as a configurable Travian-inspired ruleset unless official formula parity has been verified.

## 10. Map and Expansion

### 10.1 Map

- Configurable rectangular grid.
- Each tile has coordinates, terrain, resource/settlement type, and ownership/occupancy.
- Villages have coordinates.
- Distance calculation is configurable; use a documented formula.
- Map generation uses a seed for reproducibility.

### 10.2 Expansion

Implement in stages:

1. Found new village on a valid empty tile.
2. Validate required building/administrative prerequisites.
3. Deduct required resources and settlers/expansion points.
4. Create village and initialize resource fields.
5. Add event log and world map update.

Village conquest, loyalty reduction, and advanced expansion mechanics can follow after MVP.

## 11. AI Player System

AI players must use the same game rules and command validation as the human player.

### 11.1 AI profiles

Create configurable profiles:

- `CASUAL`
- `RAIDER`
- `ECONOMIST`
- `DEFENDER`
- `COMPETITIVE`
- `ALLIANCE_LEADER`

Profile parameters:

- aggression
- economy priority
- expansion priority
- risk tolerance
- scouting frequency
- alliance tendency
- retaliation tendency
- target selection weights

### 11.2 AI decision pipeline

```text
Observe permitted information
  → Update internal memory
  → Select strategic goal
  → Generate candidate actions
  → Score actions
  → Select legal action
  → Submit command to engine
  → Observe outcome
  → Update plan
```

Use utility scoring initially. Example factors:

- resource shortage
- building ROI
- military strength vs target
- expected loot
- travel time
- expected casualties
- crop balance
- risk of retaliation
- alliance obligations

AI must not access hidden troop counts or resources unless it has scouted them or received valid intelligence.

### 11.3 AI scheduling

- Do not make every AI decide every second.
- Schedule decisions with configurable intervals and jitter.
- Use deterministic seeded jitter for reproducible tests.
- AI decision processing must be bounded so large worlds do not freeze the UI.

## 12. AI Game Master

The Game Master is a director and narrative layer, not the rules engine.

### 12.1 Responsibilities

- Monitor world statistics and player progress.
- Identify regional power imbalances.
- Coordinate AI strategic goals and diplomacy.
- Generate optional world events.
- Create narrative summaries, messages, and battle report descriptions.
- Maintain a coherent world history.
- Adjust pacing within explicitly configured limits.

### 12.2 Forbidden responsibilities

The Game Master must not:

- directly add resources or troops
- change combat results
- bypass construction/training timers
- reveal hidden information
- force an AI attack without a legal command
- modify player state to guarantee a story outcome
- change balance parameters during a match without a logged, explicit difficulty rule

### 12.3 LLM interface

Define an interface such as:

```python
class GameMasterProvider:
    def create_world_event(self, world_summary, constraints) -> WorldEventProposal:
        ...

    def generate_message(self, context, constraints) -> str:
        ...

    def propose_strategy(self, ai_observation, goals) -> StrategyProposal:
        ...
```

Validate all LLM outputs using Pydantic schemas. If the model is unavailable, malformed, or slow, fall back to deterministic rule-based behavior.

LLM-generated content should be flavor text unless converted into a validated engine command.

## 13. Diplomacy and Alliances

MVP diplomacy:

- propose alliance
- accept/reject alliance
- non-aggression pact with expiry
- declare war
- request/send reinforcements
- alliance membership
- alliance event log

Later:

- alliance roles
- shared map intelligence
- coordinated attacks
- alliance objectives
- alliance leaderboard

AI diplomacy should consider trust, common enemies, relative power, proximity, and prior conflicts. All treaty effects must be explicit game rules.

## 14. World Events and PvP Feel

Use events to make the world feel alive, but do not script outcomes.

Examples:

- border conflict
- regional resource competition
- alliance formation
- AI rivalry
- endgame race
- world announcement
- player receives a diplomatic message

Each event should have:

- event ID and type
- trigger condition
- participants
- allowed effects
- start/end time
- visibility rules
- event log entries

Events may create objectives or encourage AI behavior. They must not grant hidden unfair advantages.

## 15. World Clock and Offline Progress

### 15.1 Clock

Implement a world clock with:

- world speed multiplier
- pause/resume
- saved last simulation timestamp
- current simulated time
- event queue

Use UTC timestamps internally. Display local time in the UI.

### 15.2 Offline catch-up

On game load:

1. Read the saved simulation time.
2. Determine elapsed real time.
3. Convert elapsed real time to world time using speed settings.
4. Process due events chronologically.
5. Accrue resources between events.
6. Resolve arrivals, battles, returns, starvation, and completions in the correct order.
7. Save the resulting state and new timestamp.

Add a maximum catch-up safety limit and a resumable processing strategy for very long offline periods. Never skip combat or troop-arrival events just to accelerate catch-up.

### 15.3 Event ordering

Document and test simultaneous events. For example:

- resource accrual up to event time
- construction/training completion
- army arrival and combat
- loot and return order
- AI decisions after world state is updated

The exact priority is a game rule and must remain stable.

## 16. Database and Persistence

Use SQLite with migrations.

Suggested tables:

- `worlds`
- `players`
- `villages`
- `resource_balances`
- `resource_fields`
- `buildings`
- `construction_queue`
- `unit_definitions`
- `troop_balances`
- `training_queue`
- `armies`
- `army_orders`
- `world_events`
- `event_queue`
- `battle_reports`
- `alliances`
- `alliance_members`
- `diplomacy`
- `ai_profiles`
- `ai_memory`
- `world_snapshots`
- `command_log`

Requirements:

- foreign keys enabled
- transactions for commands and combat resolution
- migrations for schema changes
- backups before destructive migration
- event processing idempotency
- command log for debugging and replay where practical

Do not store derived values redundantly unless there is a documented reason.

## 17. Local API

Create API endpoints for:

- create/load world
- get world overview
- get map
- get village
- get resource/building/troop details
- upgrade building
- train troops
- send army
- preview combat
- get battle reports
- get messages/events
- manage diplomacy
- pause/resume
- save/export/import world

Use request/response schemas. Validate all inputs. Bind the server to localhost by default; do not expose it to the LAN unless the user explicitly enables that.

## 18. Frontend Requirements

Main screens:

1. World map
2. Village overview
3. Resource fields
4. Buildings
5. Troop training
6. Rally point / army orders
7. Combat simulator
8. Battle reports
9. Alliance and diplomacy
10. Rankings
11. Messages and world events
12. Settings and save management

UI should show timers and update them locally, but the backend remains authoritative.

## 19. Windows Launcher

Create a launcher that:

- checks required runtime/environment
- starts the local backend
- waits for health endpoint
- opens the local web client
- displays useful startup errors
- supports clean shutdown
- does not require administrator privileges unless unavoidable

Provide setup instructions and a one-command development start.

## 20. Testing and Acceptance Criteria

### Economy

- Resources accrue correctly over elapsed time.
- Storage caps work.
- Costs are deducted exactly once.
- Crop upkeep is correct.
- Offline accrual matches online accrual for equivalent elapsed time.

### Construction and training

- Valid orders complete at the correct simulated time.
- Invalid orders are rejected.
- Duplicate event processing does not duplicate completion.
- Queues persist after restart.

### Combat

- Same inputs produce the same result.
- Casualties never exceed available troops.
- Loot never exceeds available resources or carrying capacity.
- Reports match resolved results.
- Combat is transactional.

### AI

- AI cannot issue illegal commands.
- AI cannot access hidden information.
- AI makes progress in a test world.
- AI profiles produce measurably different behavior.
- AI can operate without an LLM.

### Offline simulation

- Timers progress while the app is closed.
- All due events are processed in order.
- Long catch-up does not freeze indefinitely.
- Reopening the game does not duplicate events or rewards.

### PvP simulation

Run automated simulation matches with 20+ AI players. Track:

- villages per player
- resource production
- troop power
- attack frequency
- casualty rate
- alliance size
- player survival
- endgame completion time

Use these metrics to tune balance rather than relying only on manual play.

## 21. Phased Implementation for Kilo Code

### Phase 0 — Repository and project skeleton

- Inspect repository.
- Create project structure.
- Configure Python environment, linting, formatting, and tests.
- Add README and implementation status.
- Deliverable: app starts and test suite runs.

### Phase 1 — Rules data and core models

- Define resources, buildings, troops, map tiles, players, villages.
- Store rules in JSON/YAML or typed Python data files.
- Add validation.
- Deliverable: load rules and create a seeded world.

### Phase 2 — Economy and construction

- Resource production and storage.
- Building costs, prerequisites, levels, effects.
- Construction queue.
- Deliverable: tests for economy and building progression.

### Phase 3 — World clock and event queue

- Persistent event queue.
- Simulated time and speed.
- Offline catch-up.
- Idempotent event processing.
- Deliverable: construction completes correctly after restart.

### Phase 4 — Troops and movement

- Unit definitions and training queue.
- Map distance and travel time.
- Army orders and return journeys.
- Deliverable: troops can be trained and sent between villages.

### Phase 5 — Combat and reports

- Deterministic combat resolver.
- Raid/full attack/scout.
- Loot and casualties.
- Battle reports.
- Deliverable: automated combat tests and simulator endpoint.

### Phase 6 — AI Players

- AI profiles.
- Observation and memory.
- Utility-based planning.
- Legal command submission.
- Deliverable: AI players independently develop and attack.

### Phase 7 — Expansion and diplomacy

- Found village.
- Alliance, war, non-aggression, reinforcements.
- Deliverable: AI and human can expand and interact diplomatically.

### Phase 8 — AI Game Master

- World monitoring.
- Event proposals.
- Narrative messages.
- LLM adapter and deterministic fallback.
- Deliverable: AI Master creates coherent world activity without cheating.

### Phase 9 — Web client

- World map and village UI.
- Timers, queues, army movement.
- Reports, messages, rankings.
- Deliverable: playable local web game.

### Phase 10 — PvP world simulation and balance

- 20–100 AI players.
- Automated long-running simulations.
- Balance metrics and tuning.
- Endgame and victory.
- Deliverable: complete local match from start to finish.

### Phase 11 — Windows packaging

- Launcher.
- Local startup/shutdown.
- Save backups.
- User documentation.
- Deliverable: playable Windows build.

## 22. Suggested Repository Structure

```text
travian-local/
├── README.md
├── docs/
│   ├── GAME_RULES.md
│   ├── ARCHITECTURE.md
│   ├── IMPLEMENTATION_STATUS.md
│   ├── AI_DESIGN.md
│   └── BALANCE.md
├── config/
│   ├── game_speed.json
│   ├── resources.json
│   ├── buildings.json
│   ├── troops.json
│   └── ai_profiles.json
├── src/
│   └── game/
│       ├── api/
│       ├── models/
│       ├── repositories/
│       ├── engine/
│       │   ├── economy.py
│       │   ├── construction.py
│       │   ├── training.py
│       │   ├── movement.py
│       │   ├── combat.py
│       │   ├── expansion.py
│       │   └── world_clock.py
│       ├── ai/
│       │   ├── player_agent.py
│       │   ├── utility_planner.py
│       │   ├── diplomacy.py
│       │   ├── game_master.py
│       │   └── llm_provider.py
│       ├── events/
│       ├── reports/
│       └── main.py
├── frontend/
├── launcher/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── simulation/
└── scripts/
    ├── create_world.py
    └── run_simulation.py
```

Adapt this structure to the existing repository instead of replacing it blindly.

## 23. First Task to Give Kilo Code

Start with **Phase 0 only**.

Prompt:

> Read `docs/TRAVIAN_LOCAL_PVP_PLAN.md` completely. Inspect the existing repository and report its current structure, language, dependencies, and implementation status. Do not implement gameplay yet. Propose a minimal project skeleton aligned with the plan, identify any conflicts with existing files, then create/update the skeleton, README, and `docs/IMPLEMENTATION_STATUS.md`. Add a basic health/start test and run it. Preserve existing work. Report changed files, commands run, test results, and the next phase.

After Phase 0 is verified, ask Kilo Code to implement Phase 1. Continue one phase at a time.

## 24. Definition of Done

The project is complete when:

- The game starts locally on Windows.
- A world can be created, saved, closed, and reopened.
- Resource production and timers continue while offline.
- The human player can build, train, scout, raid, attack, defend, and expand.
- AI players follow legal rules and pursue distinct strategies.
- AI alliances and wars create coordinated PvP-like activity.
- AI Game Master generates contextual events and messages without changing authoritative game state.
- Combat is reproducible and covered by tests.
- A complete match can reach its endgame and victory condition.
- The game remains playable with the local LLM disabled.
