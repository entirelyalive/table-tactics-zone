from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Dict, List, Optional


@dataclass
class Position:
    """Simple 2D position for sandbox movement."""

    x: float
    y: float


@dataclass
class UnitState:
    """Live representation of a unit during a scenario."""

    unit_id: str
    profile_id: str
    position: Position
    wounds: int
    is_active: bool = True

    def move(self, new_position: Position) -> "UnitState":
        return replace(self, position=new_position)

    def apply_damage(self, amount: int) -> "UnitState":
        remaining = max(0, self.wounds - amount)
        return replace(self, wounds=remaining, is_active=remaining > 0)


@dataclass
class GameState:
    """Stateful snapshot of the battlefield."""

    units: Dict[str, UnitState]
    turn: int = 1
    phase: str = "movement"

    def clone(self) -> "GameState":
        return GameState(units={k: replace(v) for k, v in self.units.items()}, turn=self.turn, phase=self.phase)

    def with_unit(self, unit: UnitState) -> "GameState":
        units = {**self.units, unit.unit_id: unit}
        return replace(self, units=units)

    def remove_unit(self, unit_id: str) -> "GameState":
        units = dict(self.units)
        units.pop(unit_id, None)
        return replace(self, units=units)


@dataclass
class ScenarioBundle:
    """Package containing everything needed to reproduce a scenario."""

    roster_name: str
    roster_version: str
    rng_master_seed: int
    initial_state: GameState
    event_log: List[Dict] = field(default_factory=list)
    metadata: Optional[Dict] = None

    def to_dict(self) -> Dict:
        return {
            "roster_name": self.roster_name,
            "roster_version": self.roster_version,
            "rng_master_seed": self.rng_master_seed,
            "initial_state": serialize_state(self.initial_state),
            "event_log": self.event_log,
            "metadata": self.metadata or {},
        }

    @staticmethod
    def from_dict(data: Dict) -> "ScenarioBundle":
        return ScenarioBundle(
            roster_name=data["roster_name"],
            roster_version=data["roster_version"],
            rng_master_seed=int(data["rng_master_seed"]),
            initial_state=deserialize_state(data["initial_state"]),
            event_log=list(data.get("event_log", [])),
            metadata=data.get("metadata"),
        )


def serialize_state(state: GameState) -> Dict:
    return {
        "units": {uid: serialize_unit(u) for uid, u in state.units.items()},
        "turn": state.turn,
        "phase": state.phase,
    }


def serialize_unit(unit: UnitState) -> Dict:
    return {
        "unit_id": unit.unit_id,
        "profile_id": unit.profile_id,
        "position": {"x": unit.position.x, "y": unit.position.y},
        "wounds": unit.wounds,
        "is_active": unit.is_active,
    }


def deserialize_state(data: Dict) -> GameState:
    return GameState(
        units={uid: deserialize_unit(u) for uid, u in data["units"].items()},
        turn=int(data.get("turn", 1)),
        phase=data.get("phase", "movement"),
    )


def deserialize_unit(data: Dict) -> UnitState:
    return UnitState(
        unit_id=data["unit_id"],
        profile_id=data["profile_id"],
        position=Position(x=float(data["position"]["x"]), y=float(data["position"]["y"])),
        wounds=int(data["wounds"]),
        is_active=bool(data.get("is_active", True)),
    )
