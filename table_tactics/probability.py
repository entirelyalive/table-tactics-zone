from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Tuple

from .roster import UnitProfile, WeaponProfile
from .state import UnitState


@dataclass
class ProbabilityResult:
    hit_chance: float
    wound_chance: float
    expected_damage: float
    damage_distribution: Tuple[float, ...]

    def sample_damage(self, rng: random.Random) -> int:
        distribution = self.damage_distribution
        cumulative = 0.0
        roll = rng.random()
        for damage, probability in enumerate(distribution):
            cumulative += probability
            if roll <= cumulative:
                return damage
        return len(distribution) - 1


class ProbabilityEngine:
    def resolve_attack(self, weapon: WeaponProfile, attacker: UnitProfile, target: UnitState) -> ProbabilityResult:
        hit_prob = self._d6_success(weapon.skill)
        wound_prob = self._wound_success(weapon.strength, target)
        unsaved = self._unsaved_probability(target, weapon.armor_penetration)
        expected_wounds = weapon.attacks * hit_prob * wound_prob * unsaved
        distribution = self._build_damage_distribution(expected_wounds, weapon.damage)
        return ProbabilityResult(
            hit_chance=hit_prob,
            wound_chance=wound_prob,
            expected_damage=expected_wounds,
            damage_distribution=distribution,
        )

    def _d6_success(self, target_number: int) -> float:
        return max(0, min(6, 7 - target_number)) / 6

    def _wound_success(self, strength: int, target: UnitState) -> float:
        if strength >= target.wounds * 2:
            return 5 / 6
        if strength > target.wounds:
            return 4 / 6
        if strength == target.wounds:
            return 3 / 6
        if strength * 2 <= target.wounds:
            return 1 / 6
        return 2 / 6

    def _unsaved_probability(self, target: UnitState, ap: int) -> float:
        modified_save = min(6, max(2, target.wounds + ap))
        fail = (modified_save - 1) / 6
        return fail

    def _build_damage_distribution(self, expected_wounds: float, damage: int) -> Tuple[float, ...]:
        max_damage = min(10, math.ceil(expected_wounds + damage))
        probabilities = []
        remaining = 1.0
        for dmg in range(max_damage):
            probability = min(remaining, expected_wounds / (dmg + damage + 1))
            probabilities.append(max(0.0, min(1.0, probability)))
            remaining = max(0.0, remaining - probability)
        if remaining > 0:
            probabilities.append(remaining)
        total = sum(probabilities)
        normalized = tuple(p / total for p in probabilities)
        return normalized
