from __future__ import annotations

import argparse
import json
from pathlib import Path

from .actions import AttackAction, MoveAction, apply_action
from .events import EventLog
from .roster import CanonicalRoster, UnitProfile, WeaponProfile
from .serialization import load_bundle, save_bundle
from .state import GameState, Position, ScenarioBundle, UnitState


def build_demo_roster() -> CanonicalRoster:
    bolt_rifle = WeaponProfile(name="Bolt Rifle", attacks=2, skill=3, strength=4, armor_penetration=1, damage=1)
    profile = UnitProfile(
        profile_id="demo_marine",
        name="Intercessor",
        move=6,
        toughness=4,
        wounds=2,
        save=3,
        leadership=6,
        objective_control=2,
        weapons=[bolt_rifle],
    )
    return CanonicalRoster(name="Demo", version="v1", units={profile.profile_id: profile})


def build_demo_state() -> GameState:
    unit_a = UnitState(unit_id="a", profile_id="demo_marine", position=Position(0, 0), wounds=2)
    unit_b = UnitState(unit_id="b", profile_id="demo_marine", position=Position(4, 0), wounds=2)
    return GameState(units={unit_a.unit_id: unit_a, unit_b.unit_id: unit_b})


def run_demo(path: Path) -> None:
    roster = build_demo_roster()
    state = build_demo_state()
    bundle = ScenarioBundle(
        roster_name=roster.name,
        roster_version=roster.version,
        rng_master_seed=42,
        initial_state=state,
    )
    save_bundle(bundle, path)
    print(f"Demo bundle written to {path}")


def simulate_attack(bundle_path: Path) -> None:
    bundle = load_bundle(bundle_path)
    roster = build_demo_roster()
    state = bundle.initial_state
    log = EventLog()
    state = apply_action(state, roster, MoveAction(actor_id="a", destination=Position(2, 0)), log)
    state = apply_action(state, roster, AttackAction(actor_id="a", target_id="b"), log)
    bundle.event_log.extend(log.to_list())
    save_bundle(bundle, bundle_path)
    print(json.dumps(bundle.to_dict(), indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Table Tactics sandbox CLI")
    parser.add_argument("bundle", type=Path, help="Path to a ScenarioBundle JSON file")
    parser.add_argument("--simulate", action="store_true", help="Run a demo turn against the bundle")
    parser.add_argument("--demo", action="store_true", help="Create a demo bundle at the given path")
    args = parser.parse_args()

    if args.demo:
        run_demo(args.bundle)
        return

    if args.simulate:
        simulate_attack(args.bundle)
        return

    bundle = load_bundle(args.bundle)
    print(json.dumps(bundle.to_dict(), indent=2))


if __name__ == "__main__":  # pragma: no cover
    main()
