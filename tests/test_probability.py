import random

from table_tactics.cli import build_demo_roster, build_demo_state
from table_tactics.probability import ProbabilityEngine


def test_probability_engine_produces_distribution():
    roster = build_demo_roster()
    state = build_demo_state()
    unit = roster.get_unit("demo_marine")
    target = state.units["b"]
    engine = ProbabilityEngine()

    result = engine.resolve_attack(unit.weapons[0], unit, target)

    assert result.hit_chance > 0
    assert result.wound_chance > 0
    assert abs(sum(result.damage_distribution) - 1) < 1e-6

    rng = random.Random(0)
    samples = [result.sample_damage(rng) for _ in range(10)]
    assert any(sample > 0 for sample in samples)
