from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, Optional

from .events import Event, EventLog
from .probability import ProbabilityEngine
from .roster import CanonicalRoster
from .state import GameState, Position


@dataclass
class Action:
    """An action requested by a player or simulation."""

    actor_id: str
    target_id: Optional[str] = None
    declared_seed: Optional[int] = None


@dataclass
class MoveAction(Action):
    destination: Position = field(default_factory=lambda: Position(0, 0))


@dataclass
class AttackAction(Action):
    weapon_name: Optional[str] = None


@dataclass
class EndPhaseAction(Action):
    next_phase: str = ""


def apply_action(
    state: GameState,
    roster: CanonicalRoster,
    action: Action,
    event_log: Optional[EventLog] = None,
    rng: Optional[random.Random] = None,
) -> GameState:
    """Apply an action to the game state and record an event."""

    event_log = event_log or EventLog()
    rng = rng or random.Random()

    if isinstance(action, MoveAction):
        new_state = _handle_move(state, action)
        _record(event_log, "move", {"actor": action.actor_id, "destination": _pos_dict(action.destination)})
        return new_state

    if isinstance(action, AttackAction):
        new_state = _handle_attack(state, roster, action, rng)
        _record(event_log, "attack", {"actor": action.actor_id, "target": action.target_id, "weapon": action.weapon_name})
        return new_state

    if isinstance(action, EndPhaseAction):
        new_state = state.clone()
        new_state.phase = action.next_phase
        _record(event_log, "end_phase", {"phase": action.next_phase})
        return new_state

    raise ValueError(f"Unsupported action type: {type(action)}")


def replay_events(state: GameState, roster: CanonicalRoster, events: Iterable[Event], seed: int) -> GameState:
    rng = random.Random(seed)
    for event in events:
        if event.action_type == "move":
            dest = event.payload["destination"]
            move_action = MoveAction(actor_id=event.payload["actor"], destination=Position(x=dest["x"], y=dest["y"]))
            state = _handle_move(state, move_action)
        elif event.action_type == "attack":
            attack_action = AttackAction(
                actor_id=event.payload["actor"],
                target_id=event.payload.get("target"),
                weapon_name=event.payload.get("weapon"),
            )
            state = _handle_attack(state, roster, attack_action, rng)
        elif event.action_type == "end_phase":
            state = state.clone()
            state.phase = event.payload["phase"]
        else:  # pragma: no cover - future extension
            raise ValueError(f"Unknown event type: {event.action_type}")
    return state


def _handle_move(state: GameState, action: MoveAction) -> GameState:
    unit = state.units[action.actor_id]
    return state.with_unit(unit.move(action.destination))


def _handle_attack(state: GameState, roster: CanonicalRoster, action: AttackAction, rng: random.Random) -> GameState:
    attacker = state.units[action.actor_id]
    target = state.units[action.target_id] if action.target_id else None
    profile = roster.get_unit(attacker.profile_id)

    if not target:
        return state

    weapon = _select_weapon(profile, action.weapon_name)
    engine = ProbabilityEngine()
    probability = engine.resolve_attack(weapon, profile, target)

    wounds_inflicted = probability.sample_damage(rng)
    updated_target = target.apply_damage(wounds_inflicted)
    new_state = state.with_unit(updated_target)
    if not updated_target.is_active:
        new_state = new_state.remove_unit(updated_target.unit_id)
    return new_state


def _select_weapon(profile, weapon_name: Optional[str]):
    if weapon_name:
        for weapon in profile.weapons:
            if weapon.name == weapon_name:
                return weapon
        raise ValueError(f"Weapon {weapon_name} not found for {profile.name}")
    return profile.weapons[0]


def _pos_dict(pos: Position) -> Dict[str, float]:
    return {"x": pos.x, "y": pos.y}


def _record(log: EventLog, action_type: str, payload: Dict) -> None:
    log.append(Event(index=len(log), action_type=action_type, payload=payload))


Resolver = Callable[[GameState, Action], GameState]
