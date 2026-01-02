"""Table Tactics core package.

This package provides a sandbox-friendly rules-agnostic toolkit for
building tabletop tactics simulations. The implementation follows the
InitialPlan blueprint in this repository and focuses on deterministic
replay, probability previews, and scenario bundle management.
"""

__all__ = [
    "Position",
    "UnitProfile",
    "WeaponProfile",
    "CanonicalRoster",
    "UnitState",
    "GameState",
    "ScenarioBundle",
    "Action",
    "MoveAction",
    "AttackAction",
    "EndPhaseAction",
    "Event",
    "EventLog",
    "ProbabilityResult",
    "ProbabilityEngine",
    "apply_action",
    "replay_events",
    "save_bundle",
    "load_bundle",
]

from .state import GameState, Position, ScenarioBundle, UnitState
from .roster import CanonicalRoster, UnitProfile, WeaponProfile
from .actions import Action, AttackAction, EndPhaseAction, MoveAction, apply_action, replay_events
from .events import Event, EventLog
from .probability import ProbabilityEngine, ProbabilityResult
from .serialization import load_bundle, save_bundle
