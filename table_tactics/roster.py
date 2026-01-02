from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class WeaponProfile:
    name: str
    attacks: int
    skill: int  # target number on d6
    strength: int
    armor_penetration: int
    damage: int


@dataclass
class UnitProfile:
    profile_id: str
    name: str
    move: int
    toughness: int
    wounds: int
    save: int
    leadership: int
    objective_control: int
    weapons: List[WeaponProfile]


@dataclass
class CanonicalRoster:
    name: str
    version: str
    units: Dict[str, UnitProfile]

    def get_unit(self, profile_id: str) -> UnitProfile:
        try:
            return self.units[profile_id]
        except KeyError as exc:
            raise KeyError(f"Unknown profile_id: {profile_id}") from exc
