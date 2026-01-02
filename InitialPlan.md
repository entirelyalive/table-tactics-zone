
# Part 1 — Product Definition and Scope

## 1.1 Product Overview

This application is a **desktop-based tactical sandbox and analysis tool for tabletop miniatures wargames**.

It is **not** a digital version of any tabletop game, nor a rules authority, nor a turn-based strategy game in the conventional video-game sense. Instead, it is a **fast, rewindable, probability-aware simulation environment** designed to support tactical learning, experimentation, and solo analysis.

The system prioritizes:

* spatial reasoning
* sequencing decisions
* probabilistic intuition
* counterfactual exploration (“what if I had done X instead of Y”)

The application is intentionally permissive and sandbox-oriented. Strict rules enforcement, list legality, and campaign progression are explicitly *non-goals* for the core system.

---

## 1.2 Core Use Cases

The product is designed to support the following primary use cases.

### 1.2.1 Tactical Intuition and Learning

Enable players to understand unit capabilities, target selection, and positional tradeoffs without requiring manual probability calculations or years of tabletop experience.

Key characteristics:

* Visual overlays for threat, effectiveness, and outcome distributions
* Optional deterministic (“average”) resolution to remove dice variance during learning
* No requirement to fully resolve or complete games

### 1.2.2 Tactical Practice and Replay

Allow users to practice battlefield tactics (movement, target priority, sequencing) in isolation or in partial scenarios.

Key characteristics:

* Arbitrary board states (not limited to game start)
* Rewind, branching, and replay of decisions
* Ability to recreate and analyze turns from real tabletop games

### 1.2.3 Solo Play and Scenario Pressure

Provide simple AI-driven opposition to generate pressure and decision-making contexts for solo users.

Key characteristics:

* AI as a decision policy, not a narrative opponent
* Multiple AI modes (greedy, constrained-random, random)
* AI exists to create situations worth analyzing, not to “win” the software

---

## 1.3 Explicit Non-Goals

The following are *explicitly out of scope* for the core application and should not influence architectural decisions.

* Acting as an official or authoritative rules interpreter
* Enforcing list legality, points limits, or detachment requirements
* Replicating tabletop campaigns, Crusade, or narrative progression
* Competing with full digital strategy games
* Publishing or distributing proprietary rules data
* Providing multiplayer networking or matchmaking (v1–v2)

Any feature proposal should be evaluated against these non-goals to prevent scope drift.

---

## 1.4 Supported Game Systems (Conceptual)

The application is **system-agnostic by design** and supports multiple tabletop game systems through modular system files (“rules modules”).

### Initial Target (v1)

* **One Page Rules: Grimdark Future**
* Import source: **Army Forge exports**

### Future Targets (non-exhaustive)

* Warhammer 40,000
* Age of Sigmar
* Warhammer: The Old World
* Kill Team
* One Page Rules: Fantasy / Skirmish
* Last Argument of Kings
* Additional community-supported systems

The core application must not assume any single system’s mechanics, phase order, or unit structure.

---

## 1.5 Product Philosophy and Design Principles

These principles should guide all implementation decisions.

### 1.5.1 Sandbox First

The user is allowed to:

* place units freely
* violate turn order
* adjust board state arbitrarily
* explore “illegal” or hypothetical scenarios

The system may *inform* the user but must not *police* them by default.

### 1.5.2 Speed Over Exhaustive Fidelity

The tool must feel responsive and lightweight:

* previews and overlays must be fast
* iteration must be cheap
* partial fidelity is acceptable when it improves insight

Accuracy is valuable only insofar as it improves tactical understanding.

### 1.5.3 Visualization Over Prescription

The system surfaces information but does not make decisions for the user.

Overlays, probabilities, and metrics exist to:

* illuminate consequences
* expose tradeoffs
* build intuition

They must not become “correct move” indicators.

### 1.5.4 Determinism and Reproducibility

All actions must be replayable and deterministic when required:

* RNG must be seedable and logged
* scenarios must reproduce exactly when reopened
* rewind and branching are core features, not add-ons

---

## 1.6 User Experience: Canonical Flow

This defines the **canonical happy path** the system must support.

1. User launches the application.
2. User selects:

   * one **system module** (e.g., OPR Grimdark Future)
   * two **army import files** (v1: Army Forge exports)
3. The environment loads:

   * a default board
   * default terrain palette
   * all imported units appear in two “toy boxes” (one per army)
4. User configures the scenario state:

   * turn number
   * phase (deployment, movement, shooting, etc.)
   * active player
   * resolution mode (dice vs average)
5. User places units and terrain freely.
6. User proceeds through phases using system-defined phase order.
7. At any point, the user may:

   * pause
   * rewind
   * branch the timeline
   * save the scenario

Completing a full game is optional and not required for value.

---

## 1.7 Modular System Files (“Rules Modules”)

Each supported game system is delivered as a **self-contained module**.

A system module is responsible for:

* defining phase structure
* defining legal actions per phase
* interpreting imported roster data
* resolving actions probabilistically or deterministically
* providing tactical visualization data (“visual hints”)

The core application:

* does not encode system rules
* does not store faction data
* does not assume fixed phase order

The system module is loaded dynamically at runtime based on user selection.

---

## 1.8 Import Philosophy

The application treats imported army files as **authoritative input**.

* No internal unit database is maintained by the application.
* No duplication of faction or unit data is required.
* Whatever the listbuilder export specifies is treated as truth.

Imports are normalized structurally but **not semantically validated** by default.

This approach:

* avoids legal exposure
* leverages existing community maintenance
* supports homebrew and experimental lists naturally

Semantic interpretation (e.g., “this weapon is anti-tank”) is the responsibility of the selected system module.

---

## 1.9 Terminology (Foundational)

The following terms are used consistently throughout the specification.

* **System Module**
  A plugin defining the mechanics, phases, and interpretations of a tabletop game system.

* **Importer Module**
  A parser that converts a listbuilder export file into a canonical intermediate representation.

* **Canonical Roster**
  A normalized, system-agnostic representation of an imported army list.

* **Game State**
  The complete snapshot of the battlefield, entities, statuses, turn, and phase.

* **Event**
  An immutable record of a user or system action applied to the game state.

* **Scenario Bundle**
  A saved package containing rosters, initial state, event log, RNG seeds, and module versions.

* **Visual Hints**
  Computed overlays and metrics (targets, ranges, probabilities) supplied by a system module to the UI.

---

## 1.10 Success Criteria for Part 1

Part 1 is considered successfully implemented when:

* The application can launch and load a system module dynamically.
* Two army files can be imported and displayed as manipulable unit objects.
* The user can freely configure board state, turn, and phase.
* No rules logic exists in the host application itself.
* The system clearly communicates that it is a sandbox and analysis tool, not a rules authority.

---


# Part 2 — Core Data Schemas and Module Interfaces

## 2.1 Purpose of This Section

This section defines the **canonical data models and interfaces** that separate:

* importers from rules logic
* rules logic from UI
* runtime state from saved scenarios
* core host functionality from system modules

All schemas defined here are:

* versioned
* serializable
* deterministic
* system-agnostic unless explicitly stated otherwise

No system-specific rules or faction data appear in this layer.

---

## 2.2 Canonical Roster Schema

### 2.2.1 Role of the Canonical Roster

The **Canonical Roster** is an intermediate representation produced by importers and consumed by system modules.

Its purpose is:

* to normalize structure across listbuilders
* to preserve *all* information provided by the import
* to avoid semantic interpretation at this stage

Importers MUST NOT apply game logic, legality checks, or probability assumptions.

---

### 2.2.2 CanonicalRoster (Top-Level)

```
CanonicalRoster {
  schema_version: string
  source: {
    importer_id: string
    importer_version: string
    original_format: string
    raw_metadata: map<string, any>
  }
  army_id: string
  army_name: string
  factions: string[]
  units: UnitEntry[]
  notes: string?
}
```

---

### 2.2.3 UnitEntry

Represents a single unit entry from the roster.

```
UnitEntry {
  unit_id: string
  name: string
  count: integer
  model_count: integer?
  profiles: ProfileBlock[]
  weapons: WeaponEntry[]
  abilities: AbilityEntry[]
  upgrades: UpgradeEntry[]
  keywords: string[]
  tags: map<string, string|number|boolean>
  cost: number?
  notes: string?
}
```

Notes:

* `count` is number of identical units.
* `model_count` is optional and may be unknown or implicit.
* `tags` are free-form and importer-defined.

---

### 2.2.4 WeaponEntry

```
WeaponEntry {
  weapon_id: string
  name: string
  profiles: ProfileBlock[]
  keywords: string[]
  tags: map<string, string|number|boolean>
}
```

Weapons may have multiple profiles (e.g., firing modes).

---

### 2.2.5 AbilityEntry

```
AbilityEntry {
  ability_id: string
  name: string
  description: string?
  keywords: string[]
  tags: map<string, string|number|boolean>
}
```

Descriptions are optional and treated as opaque text by the engine.

---

### 2.2.6 ProfileBlock

A generic stat container.

```
ProfileBlock {
  profile_id: string
  name: string?
  stats: map<string, number|string>
}
```

Examples:

* weapon profiles
* model statlines
* alternate configurations

No stat names are reserved at this layer.

---

### 2.2.7 Design Constraints

* Importers MUST preserve all data even if unused.
* No assumptions are made about stat semantics.
* IDs must be stable within a roster.
* CanonicalRoster must be fully serializable.

---

## 2.3 Game State Schema

### 2.3.1 Role of GameState

**GameState** represents the complete, authoritative battlefield state at a given moment.

It is:

* derived from an initial state + event log
* independent of any specific UI
* interpreted by system modules

---

### 2.3.2 GameState (Top-Level)

```
GameState {
  schema_version: string
  system_id: string
  turn_number: integer
  phase_id: string
  active_player: PlayerId
  players: PlayerState[]
  board: BoardState
  entities: map<EntityId, EntityState>
  global_statuses: StatusEffect[]
}
```

---

### 2.3.3 PlayerState

```
PlayerState {
  player_id: string
  name: string
  army_id: string
  command_points: number?
  reserves: EntityId[]
}
```

---

### 2.3.4 BoardState

```
BoardState {
  width: number
  height: number
  unit: "inches" | "cm"
  deployment_zones: DeploymentZone[]
}
```

---

### 2.3.5 EntityState

Used for units, terrain, objectives, markers.

```
EntityState {
  entity_id: string
  entity_type: "unit" | "terrain" | "objective" | "marker"
  owner: PlayerId?
  position: {
    x: number
    y: number
    rotation: number
  }
  footprint: {
    shape: "circle" | "rectangle" | "polygon"
    dimensions: number[] 
  }
  stats_snapshot: map<string, number|string>
  wounds: number?
  statuses: StatusEffect[]
  tags: map<string, any>
}
```

Notes:

* `stats_snapshot` is frozen at spawn time unless modified by events.
* Footprint geometry is authoritative for LOS/range queries.

---

### 2.3.6 StatusEffect

```
StatusEffect {
  status_id: string
  source: string
  parameters: map<string, any>
  duration: "instant" | "phase" | "turn" | "persistent"
}
```

System modules define semantics of statuses.

---

## 2.4 Event Model

### 2.4.1 Event Philosophy

Events are:

* immutable
* append-only
* the sole means of changing GameState

GameState is always reproducible by replaying events.

---

### 2.4.2 Event (Generic)

```
Event {
  event_id: string
  event_type: string
  timestamp: number
  actor: PlayerId?
  payload: map<string, any>
  rng_seed: number?
}
```

Examples of `event_type`:

* DeployEntity
* MoveEntity
* DeclareAttack
* ResolveAttack
* ApplyDamage
* EndPhase
* EndTurn

The host does not interpret payload contents; system modules do.

---

## 2.5 Scenario Bundle Schema

### 2.5.1 Purpose

A **Scenario Bundle** is a complete, portable snapshot for:

* saving
* replaying
* branching
* debugging
* sharing

---

### 2.5.2 ScenarioBundle

```
ScenarioBundle {
  schema_version: string
  created_at: timestamp
  system_module: {
    system_id: string
    version: string
  }
  import_sources: ImportSourceInfo[]
  initial_state: GameState
  event_log: Event[]
  rng_master_seed: number
  notes: string?
}
```

---

### 2.5.3 ImportSourceInfo

```
ImportSourceInfo {
  army_id: string
  importer_id: string
  importer_version: string
  source_hash: string
}
```

---

## 2.6 System Module Interface

### 2.6.1 Module Manifest

Each system module must provide a manifest file.

```
SystemModuleManifest {
  system_id: string
  name: string
  version: string
  supported_importers: string[]
  api_version: string
  capabilities: string[]
}
```

Example capabilities:

* model_level_play
* alternating_activations
* morale_phase
* spellcasting
* reaction_actions

---

### 2.6.2 Required System Module Functions

System modules must implement the following interface.

```
initialize(canonical_rosters: CanonicalRoster[]) -> GameState
```

```
get_phase_order() -> PhaseDefinition[]
```

```
get_available_actions(state: GameState) -> ActionDefinition[]
```

```
validate_action(state: GameState, action: Action) -> ValidationResult
```

```
apply_action(
  state: GameState,
  action: Action,
  resolution_mode: "dice" | "average"
) -> Event[]
```

```
get_visual_hints(
  state: GameState,
  context: ActionContext
) -> VisualHints
```

---

### 2.6.3 PhaseDefinition

```
PhaseDefinition {
  phase_id: string
  name: string
  active_player_policy: "single" | "alternating" | "simultaneous"
  allowed_actions: string[]
}
```

---

## 2.7 Visual Hints Contract

### 2.7.1 Purpose

VisualHints are *advisory outputs* only.

They:

* inform the UI
* do not alter state
* must be fast and cacheable

---

### 2.7.2 VisualHints

```
VisualHints {
  target_hints: TargetHint[]
  line_hints: LineHint[]
  distribution_hints: DistributionHint[]
  warnings: string[]
}
```

---

### 2.7.3 TargetHint

```
TargetHint {
  attacker_id: EntityId
  target_id: EntityId
  metrics: map<string, number>
}
```

Example metrics:

* expected_wounds
* kill_probability
* charge_success_probability

---

### 2.7.4 DistributionHint

```
DistributionHint {
  label: string
  buckets: number[]
}
```

Buckets represent P(0), P(1), ..., P(N).

---

## 2.8 Importer Module Interface

```
import_roster(file_blob) -> CanonicalRoster
```

Importer modules:

* do not know about rules
* do not generate entities
* must preserve all data faithfully

---

## 2.9 Determinism Guarantees

* All randomness must be derived from recorded seeds.
* Given the same ScenarioBundle, replay MUST produce identical results.
* System modules must be pure with respect to GameState + Event input.

---

## 2.10 Success Criteria for Part 2

Part 2 is complete when:

* A CanonicalRoster can be imported and serialized.
* A System Module can initialize GameState from rosters.
* Actions can be applied via events only.
* Scenarios can be saved, replayed, and branched deterministically.
* UI can render battlefield and overlays using VisualHints without knowing system rules.

---


# Part 3 — Phase Framework, Action Model, and Resolution Pipelines

## 3.1 Purpose of This Section

This section defines:

* how turns and phases are structured across systems
* how player intent is expressed as actions
* how actions are validated, expanded, and resolved
* how deterministic replay is preserved
* how “average mode” and “dice mode” coexist

This framework must support:

* traditional IGOUGO systems
* alternating activations
* freeform sandbox operation
* partial or skipped phases
* system-defined sequencing rules

The host application does not encode phase logic. It only **orchestrates** phases provided by the active system module.

---

## 3.2 Phase Framework Overview

### 3.2.1 Conceptual Model

A **Turn** consists of an ordered list of **Phases**, as defined by the system module.

Each phase:

* determines which player(s) may act
* determines which actions are available
* determines when the phase ends

The host application:

* tracks the current phase
* asks the system module what actions are allowed
* advances phases only when the system module declares completion

---

## 3.3 Phase Definitions

### 3.3.1 PhaseDefinition (Expanded)

```
PhaseDefinition {
  phase_id: string
  name: string
  description: string?
  active_player_policy: 
    "single" | 
    "alternating" | 
    "simultaneous" | 
    "none"
  allowed_actions: string[]
  auto_advance: boolean
}
```

Notes:

* `active_player_policy = none` supports bookkeeping phases.
* `auto_advance = true` allows phases with no player input.

---

### 3.3.2 Phase Lifecycle

Each phase follows this lifecycle:

1. Phase enters
2. Zero or more actions are taken
3. Phase completion condition is met
4. Phase exits
5. Next phase begins (or turn ends)

The system module defines:

* completion conditions
* whether explicit “End Phase” actions are required

---

## 3.4 Action Model

### 3.4.1 Action Philosophy

An **Action** represents *player intent*, not immediate state mutation.

Examples:

* “Move Unit A to Position X”
* “Unit B shoots Unit C with Weapon Group Y”
* “Unit D charges Unit E”
* “End Shooting Phase”

Actions are:

* declarative
* system-interpreted
* expanded into events during resolution

---

### 3.4.2 Action (Generic Structure)

```
Action {
  action_id: string
  action_type: string
  actor: PlayerId
  source_entity: EntityId?
  targets: EntityId[]
  parameters: map<string, any>
}
```

Examples of `action_type`:

* Move
* Shoot
* Charge
* Fight
* CastAbility
* UseCommand
* EndPhase
* EndTurn

The host does not interpret `parameters`.

---

## 3.5 Action Validation

### 3.5.1 Validation Philosophy

Validation is:

* system-defined
* advisory by default
* optionally strict

The system module determines:

* whether an action is legal
* whether it is allowed in the current phase
* whether it violates system constraints

---

### 3.5.2 ValidationResult

```
ValidationResult {
  is_valid: boolean
  severity: "error" | "warning" | "info"
  message: string?
}
```

Behavior:

* `error`: action cannot be applied
* `warning`: action allowed but flagged
* `info`: informational feedback only

The host UI determines how strictly to enforce validation.

---

## 3.6 Action Resolution Pipeline

### 3.6.1 Resolution Overview

When an action is accepted, it is **resolved** by the system module into one or more Events.

Resolution is deterministic given:

* the input GameState
* the Action
* the resolution mode
* the RNG seed

---

### 3.6.2 Resolution Modes

The host supplies a resolution mode to the system module:

```
resolution_mode: "dice" | "average"
```

* `dice`: stochastic resolution using RNG
* `average`: deterministic resolution using expected-value logic

The system module must support both where meaningful.

---

### 3.6.3 apply_action Contract

```
apply_action(
  state: GameState,
  action: Action,
  resolution_mode: "dice" | "average"
) -> Event[]
```

Rules:

* Returned events must fully encode state changes.
* No hidden state mutation is allowed.
* Events must include RNG seeds if randomness is used.

---

## 3.7 Event Expansion Patterns

### 3.7.1 Simple Actions

Example: Movement

```
Action: Move(Unit A, destination)
→ Event: MoveEntity { entity_id, from, to }
```

---

### 3.7.2 Composite Actions

Example: Shooting

```
Action: Shoot(Unit A → Unit B)
→ Events:
  - DeclareAttack
  - ResolveHitRolls
  - ResolveWoundRolls
  - ResolveSaves
  - ApplyDamage
```

The number and type of events are system-defined.

---

### 3.7.3 Ordered Resolution

Some actions require sequencing and pausing.

Example:

* Shooting multiple units in order
* Alternating melee attacks

The system module:

* emits events step-by-step
* allows the host UI to pause between resolution steps

---

## 3.8 Deterministic Randomness

### 3.8.1 RNG Rules

* All randomness must be seeded.
* RNG seeds must be stored in Events.
* Replaying the same event log must reproduce identical results.

---

### 3.8.2 RNG Seed Strategy

Recommended:

* A master scenario seed
* Per-action derived seeds
* Per-event derived seeds (optional)

This allows partial replay and branching.

---

## 3.9 Average Resolution Semantics

### 3.9.1 Purpose

Average mode exists to:

* remove variance during learning
* accelerate iteration
* surface “typical” outcomes

It is not required to exactly match expected value math.

---

### 3.9.2 Recommended Approaches

System modules may choose:

* expected value with rounding policy
* median of outcome distribution
* mode of outcome distribution

The chosen policy must be:

* deterministic
* documented by the module

---

## 3.10 Visual Hint Generation

### 3.10.1 Contextual Hint Requests

The host requests visual hints during:

* action selection
* target selection
* movement preview

The system module must respond quickly and without mutating state.

---

### 3.10.2 ActionContext

```
ActionContext {
  phase_id: string
  pending_action_type: string
  source_entity: EntityId?
}
```

---

### 3.10.3 Visual Hint Expectations

Visual hints may include:

* valid targets
* expected outcomes
* success probabilities
* warnings (e.g., “out of range if target moves”)

Visual hints must:

* never change GameState
* be safe to cache
* degrade gracefully if incomplete

---

## 3.11 Phase Advancement and Turn Progression

### 3.11.1 Phase Completion

A phase completes when:

* the system module reports no further legal actions
* or an explicit EndPhase action is resolved

---

### 3.11.2 Turn Completion

Turn completion is system-defined:

* end of final phase
* or explicit EndTurn action

Turn increment logic belongs to the system module.

---

## 3.12 Sandbox Overrides

### 3.12.1 Sandbox Mode

In sandbox mode:

* validation warnings are not blocking
* actions may be applied out of phase
* phase advancement may be manual

This mode exists to support:

* scenario reconstruction
* hypothetical analysis
* instructional use

---

## 3.13 Success Criteria for Part 3

Part 3 is complete when:

* A system module can define arbitrary phase orders.
* The host can drive turns without knowing system rules.
* Actions are declared, validated, resolved, and replayed deterministically.
* Dice and average resolution coexist cleanly.
* Shooting and melee can be sequenced and paused.
* Sandbox overrides allow free experimentation without breaking replay.

---

# Part 4 — Probability Engine, Metrics, and Visual Overlays

## 4.1 Purpose of This Section

This section defines:

* how probabilistic outcomes are computed
* how “mathhammer” is expressed in a system-agnostic way
* how results are summarized into metrics
* how distributions are surfaced visually
* how performance is preserved under interactive use

The probability engine is **advisory**, not authoritative. It exists to inform decision-making, not to dictate it.

---

## 4.2 Design Principles

### 4.2.1 Distribution First, Not Single Numbers

Expected values alone are insufficient for tactical intuition. The engine must support full outcome distributions whenever feasible.

### 4.2.2 Bounded Computation

Probability calculations must be:

* bounded by meaningful limits (e.g., target wounds)
* fast enough for interactive previews
* aggressively cached

### 4.2.3 System-Agnostic Core, System-Specific Pipelines

The core engine provides primitives.
Each system module defines how those primitives are composed.

---

## 4.3 Probability Engine Architecture

### 4.3.1 Core Responsibilities

The probability engine must support:

* discrete probability distributions
* combination of independent random processes
* truncation and clamping of results
* both stochastic and deterministic resolution paths

The engine does **not** know:

* what “to hit” means
* what “armor save” means
* what a “mortal wound” is

Those semantics live in system modules.

---

### 4.3.2 Distribution Representation

All distributions are represented as discrete arrays:

```
Distribution {
  buckets: number[]  // buckets[i] = P(result == i)
}
```

Rules:

* buckets must sum to 1.0 (within floating-point tolerance)
* bucket indices represent integer outcomes
* interpretation of “result” is system-defined (e.g., wounds dealt)

---

### 4.3.3 Distribution Operations

The engine must provide the following primitive operations:

* **Convolution**
  Combine independent distributions (e.g., multiple weapons firing)

* **Scaling / Repetition**
  Apply a distribution N times (e.g., attacks per model)

* **Truncation / Clamping**
  Cap results at a maximum meaningful value (e.g., target wounds)

* **Transformation**
  Apply deterministic mappings (e.g., damage per unsaved wound)

These primitives must be deterministic and cacheable.

---

## 4.4 System-Defined Resolution Pipelines

### 4.4.1 Resolution Graph Concept

Each system module defines one or more **resolution graphs**, describing how an action’s outcome is derived.

Example (conceptual):

```
Attacks
 → Hits
 → Wounds
 → Unsaved
 → Damage
 → Casualties
```

Each node:

* consumes a distribution
* emits a new distribution
* may apply modifiers, rerolls, or branching

The probability engine executes these graphs.

---

### 4.4.2 Rerolls, Explosions, and Conditional Logic

System modules must express:

* rerolls (full or conditional)
* exploding results
* critical effects
* conditional branches

As transformations on distributions, not procedural loops.

The engine must support:

* conditional redistribution of probability mass
* composition of multiple modifiers

---

## 4.5 Metrics Computation

### 4.5.1 Metric Definition

A **Metric** is a scalar summary derived from a distribution.

Examples:

* expected_wounds
* kill_probability
* probability_at_least_1
* probability_at_least_N
* expected_remaining_wounds

Metrics are computed from distributions, not independently.

---

### 4.5.2 Standard Metrics (Core)

The host application recognizes, but does not require, the following standard metric keys:

* `expected_value`
* `probability_zero`
* `probability_nonzero`
* `probability_kill`

System modules may define additional metrics.

---

### 4.5.3 Metric Extensibility

System modules may:

* introduce custom metrics
* attach semantic meaning (labels, descriptions)
* specify which metrics are appropriate for which action types

The UI must treat metrics as opaque named values.

---

## 4.6 Visual Overlay System

### 4.6.1 Overlay Philosophy

Overlays:

* visualize *relationships*, not commands
* scale continuously, not discretely
* must degrade gracefully when data is incomplete

They are optional and user-toggleable.

---

### 4.6.2 Line Overlays (Target Relationships)

When an action involves a source and potential targets (e.g., shooting, charging), the system module may provide **LineHints**.

```
LineHint {
  source_entity: EntityId
  target_entity: EntityId
  metric_key: string
  metric_value: number
}
```

The host UI maps:

* metric_value → line thickness
* metric_value → color gradient (e.g., red → green)

The UI must allow:

* selecting which metric drives visualization
* limiting overlays to top-N targets

---

### 4.6.3 Area and Zone Overlays

System modules may request area overlays:

```
AreaHint {
  shape: "circle" | "polygon"
  geometry: number[]
  metric_key: string
  metric_value: number
}
```

Examples:

* threat ranges
* aura coverage
* charge reach zones

---

## 4.7 Distribution Visualization Widgets

### 4.7.1 DistributionHint

```
DistributionHint {
  label: string
  buckets: number[]
}
```

Requirements:

* visually communicate shape (“bell curve feel”)
* show key scalars (expected, median, kill%)
* cap bucket count at meaningful maximums

The widget must:

* support hovering for precise values
* support comparison between multiple distributions

---

### 4.7.2 Comparison Mode

The UI must support:

* side-by-side comparison of two distributions
* delta metrics (“if you shoot A instead of B”)

This is critical for tactical learning.

---

## 4.8 Performance and Caching Requirements

### 4.8.1 Interactive Constraints

Target preview and overlay generation must feel instantaneous.

Recommended constraints:

* < 50 ms for target preview refresh
* < 200 ms worst-case for complex distributions

---

### 4.8.2 Caching Strategy

Distributions should be cached based on:

* attacker effective profile
* target effective profile
* contextual modifiers (range band, cover, buffs)
* resolution mode

Cache invalidation occurs when:

* entity stats change
* positional context changes
* active system module changes

---

## 4.9 Dice Mode Integration

### 4.9.1 Dice vs Distribution Relationship

Dice mode and distribution mode must use the **same resolution pipeline**.

Dice mode:

* samples from the same underlying probability model
* uses RNG seeds stored in events

This ensures:

* conceptual consistency
* deterministic replay
* fair comparison between “average” and “rolled” outcomes

---

## 4.10 Failure and Approximation Handling

### 4.10.1 Partial Fidelity

If a system module cannot compute full distributions:

* it may provide partial metrics only
* it may return warnings in VisualHints

The UI must:

* display fidelity warnings
* avoid implying false precision

---

## 4.11 Success Criteria for Part 4

Part 4 is complete when:

* System modules can define probabilistic pipelines without UI knowledge.
* Distributions can be computed, cached, and visualized.
* Expected-value and distribution-based reasoning coexist.
* Overlays clearly convey relative effectiveness.
* Performance supports interactive tactical exploration.
* Dice and average modes produce consistent, replayable outcomes.

---


# Part 5 — Battlefield Geometry, Measurement, and Spatial Queries

## 5.1 Purpose

Define the **minimum spatial model** required to support:

* movement
* range checking
* line-of-sight (LOS)
* terrain interaction
* fast valid-target queries for overlays

This layer is **system-agnostic**.
Systems may interpret results differently, but geometry itself is neutral.

---

## 5.2 Coordinate System

### 5.2.1 World Space

* 2D continuous coordinate system
* Units are real-valued (float)
* Measurement unit stored on BoardState (`inches` or `cm`)
* Origin and orientation are arbitrary but consistent

```
Position {
  x: number
  y: number
  rotation: number   // radians or degrees, system-wide standard
}
```

No grid snapping is assumed.

---

## 5.3 Entity Footprints

### 5.3.1 Footprint Types

```
Footprint {
  shape: "circle" | "rectangle" | "polygon"
  dimensions: number[]
}
```

Examples:

* circle: `[radius]`
* rectangle: `[width, height]`
* polygon: `[x1, y1, x2, y2, ...]` (local coordinates)

Footprints define:

* collision
* distance measurement origin
* LOS blocking (if applicable)

---

## 5.4 Distance Measurement

### 5.4.1 Distance Queries

The geometry engine must support:

* entity-to-entity minimum distance
* entity-to-point distance
* point-to-point distance

Distance is always measured **edge-to-edge**, unless overridden by system rules.

---

## 5.5 Range Queries

### 5.5.1 Purpose

Used for:

* movement limits
* shooting range
* charge range
* aura coverage
* valid target discovery

### 5.5.2 Spatial Index

The engine must maintain a spatial index (grid or tree) to support:

```
query_entities_within_radius(
  origin: Position,
  radius: number
) -> EntityId[]
```

This is mandatory for performance.

---

## 5.6 Line of Sight (LOS)

### 5.6.1 Core LOS Check

LOS is a geometric ray test:

```
has_line_of_sight(
  source_entity,
  target_entity
) -> boolean | "partial"
```

Implementation requirements:

* ray from source footprint to target footprint
* blocked by terrain entities tagged as LOS-blocking

### 5.6.2 System Interpretation

The geometry engine only reports:

* clear
* blocked
* partially blocked (optional)

The **system module** decides:

* whether partial LOS counts
* whether cover applies
* whether true LOS or abstract LOS is used

---

## 5.7 Terrain Interaction

### 5.7.1 Terrain Tags

Terrain entities use tags:

* `impassable`
* `provides_cover`
* `blocks_los`
* `objective`

No semantics are enforced at geometry level.

---

## 5.8 Valid Target Computation (Critical Path)

### 5.8.1 Required Query Pattern

For a given source entity:

1. Query spatial index for entities within maximum possible range
2. Filter by:

   * ownership (enemy/friendly)
   * system-defined eligibility
   * LOS result
3. Return candidate targets only

**Never** compute probability or overlays for all entities.

---

## 5.9 Overlay Geometry Support

The geometry engine must support generating:

* line segments (source → target)
* circular zones (auras, ranges)
* polygons (objectives, zones)

These are consumed by the UI renderer.

---

## 5.10 Performance Constraints

* Range + LOS candidate discovery must be sub-linear in entity count
* Geometry queries must not allocate excessively
* All queries must be deterministic

---

## 5.11 Success Criteria for Part 5

Part 5 is complete when:

* Units and terrain exist in continuous space
* Distance, range, and LOS queries work reliably
* Valid target sets can be computed efficiently
* Systems can interpret geometry results without duplicating geometry code

---

# Part 6 — User Interface Structure, Interaction Model, and Tooling Controls

## 6.1 Purpose

Define the **minimum UI structure and interactions** required to:

* manipulate the sandbox quickly
* surface tactical information
* support rewind/branching
* remain system-agnostic

UI renders data and invokes actions; it **does not encode rules**.

---

## 6.2 Top-Level Layout

The UI is composed of four persistent regions:

1. **Battlefield Canvas (center)**

* Renders board, entities, overlays
* Primary interaction surface

2. **Army Toy Boxes (left/right)**

* One per player
* Lists undeployed units and reserves
* Drag-drop into battlefield

3. **Phase & Action Pane (bottom or side)**

* Shows current turn/phase
* Lists available actions
* Controls phase advancement

4. **Inspector / Info Pane (contextual)**

* Details for selected entity/action
* Shows distributions, metrics, warnings

Layout must be resizable and dockable.

---

## 6.3 Battlefield Interaction Model

### 6.3.1 Selection

* Click to select entity
* Shift-click for multi-select (system permitting)
* Selection drives overlays and inspectors

### 6.3.2 Manipulation

* Drag to move (sandbox mode always allowed)
* Rotate via handle or modifier key
* Snap options (on/off): rotation, measurement

Movement previews must:

* show intended path
* show range limits when applicable
* not mutate state until action is committed

---

## 6.4 Action Invocation

### 6.4.1 Action Entry Points

Actions may be initiated via:

* context menu on entity
* action list in Phase Pane
* hotkeys (optional)

UI constructs an **Action** object and submits it to the system module for validation.

---

### 6.4.2 Action Preview

Before committing an action:

* valid targets highlighted
* overlays shown (lines/zones)
* metrics and distributions displayed

Preview state must be cancelable.

---

## 6.5 Phase & Turn Controls

### 6.5.1 Phase Display

Phase Pane shows:

* current turn number
* current phase name
* active player(s)
* resolution mode (dice/average)

### 6.5.2 Advancement Controls

* End Action / Confirm Action
* End Phase (if system requires)
* End Turn (if system requires)

Sandbox mode allows manual override.

---

## 6.6 Shooting / Melee Sequencing Panes

When a phase involves ordered resolution:

* A **Resolution Pane** appears
* Lists declared actions in order
* Allows:

  * step-by-step resolve
  * pause between steps
  * inspect intermediate results

This pane is driven entirely by events emitted from the system module.

---

## 6.7 Visual Overlays Controls

### 6.7.1 Overlay Toggles

User can toggle:

* show/hide overlays
* top-N targets only
* metric driving color/thickness
* show all vs filtered targets

Defaults must be conservative to avoid clutter.

---

## 6.8 Distribution and Metrics Display

### 6.8.1 Inspector Content

When relevant, inspector shows:

* distribution widget(s)
* key metrics (expected, kill%, etc.)
* system warnings or fidelity notes

The UI treats metric keys as opaque labels.

---

## 6.9 Rewind, Undo, and Branching

### 6.9.1 Timeline Controls

UI must provide:

* undo last action
* redo
* jump to previous event
* create branch from any event

Branching creates a new scenario variant without destroying the original.

---

## 6.10 Mode Toggles

Global toggles include:

* Dice vs Average resolution
* Sandbox vs Structured mode
* Strict vs Advisory validation

These toggles affect UI behavior, not core data structures.

---

## 6.11 File Operations

UI must support:

* import army files
* select system module
* save/load Scenario Bundles
* export/share scenario (single file)

File dialogs are host-managed (desktop-native).

---

## 6.12 Accessibility and Performance Requirements

* UI updates must remain responsive under overlay load
* Battlefield rendering must degrade gracefully (e.g., hide minor overlays)
* No modal dialogs that block iteration

---

## 6.13 Success Criteria for Part 6

Part 6 is complete when:

* Users can import armies and manipulate units freely
* Actions are previewed, committed, and resolved via the UI
* Phases and turns are visible and controllable
* Overlays and distributions are discoverable but unobtrusive
* Rewind and branching are fast and reliable

---

# Part 7 — Persistence, Scenario Management, and Deterministic Replay

## 7.1 Purpose

Define the minimal persistence model to support:

* save/load of scenarios
* deterministic replay
* branching variants
* shareable bug reports (“repro bundles”)

This section relies on the ScenarioBundle/Event model from Part 2.

---

## 7.2 Save Artifact: Scenario Bundle

All persistence is based on a single file type: **ScenarioBundle**.

Must include:

* system module ID + version used
* import source fingerprints (hashes)
* initial GameState
* event log
* RNG master seed
* optional user notes

Requirement: **Loading the same ScenarioBundle must reproduce identical state and results**, including dice outcomes.

---

## 7.3 Determinism Rules

1. All randomness must be derived from:

* ScenarioBundle.rng_master_seed
* deterministic derivation from (event index, action id, etc.)
* or explicit per-event seeds stored in events

2. No system module may use:

* system clock
* non-seeded randomness
* external state

3. Replaying:

* initial_state + event_log → final_state must be stable

---

## 7.4 Checkpointing (Performance)

To avoid replaying thousands of events on every scrub:

* store **optional snapshots** every N events in-memory
* snapshots are not required in the saved bundle (v1 optional)
* if stored in bundle later, they must be treated as cache (rebuildable), not source of truth

---

## 7.5 Undo/Redo and Branching Semantics

Undo/redo is implemented as:

* moving a “current event pointer” within the event log
* state is derived from replay up to pointer (using checkpoints)

Branching:

* creates a new ScenarioBundle variant with:

  * same initial_state
  * event_log truncated to pointer
  * new events appended

Branches must not mutate the original scenario.

---

## 7.6 Save/Load UX Requirements

Save operations:

* Save (overwrite current)
* Save As (new file)
* Save Variant (branch)

Load operations:

* Open ScenarioBundle
* App verifies:

  * system module exists
  * module version compatibility
  * schema versions (with migration if supported)

If module missing:

* show error; do not attempt partial load (v1)

---

## 7.7 Import Source Tracking

ScenarioBundle must store import provenance sufficient to diagnose issues:

* importer ID + version
* file hash (source_hash)
* army_id linkage

The application must not require original army files at load time; the roster data must already be embedded or represented via initial_state (v1 approach: embed CanonicalRoster(s) or embed interpreted spawn info as part of initial_state).

**Implementation choice (recommended):**

* include CanonicalRoster[] in ScenarioBundle to enable re-initialization + debugging.

---

## 7.8 Schema Versioning and Migration

* ScenarioBundle.schema_version is mandatory.
* When schema_version differs:

  * if a migration exists, apply it on load
  * otherwise hard-fail with a clear message

Same rule for CanonicalRoster schema if stored in bundle.

---

## 7.9 “Repro Bundle” Mode

Provide an export option:

* “Export Repro Bundle”
* includes:

  * scenario bundle
  * system module manifest info
  * optional diagnostic logs (text)

Goal: a single file that lets developers reproduce a bug deterministically.

---

## 7.10 Success Criteria for Part 7

Part 7 is complete when:

* scenarios can be saved and loaded as a single file
* replay produces identical outcomes across runs
* undo/redo works via event pointer movement
* branching produces independent variants
* developers can reproduce issues from a shared bundle
