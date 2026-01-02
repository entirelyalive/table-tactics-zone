import json
import random

from table_tactics.actions import AttackAction, MoveAction, apply_action, replay_events
from table_tactics.cli import build_demo_roster, build_demo_state
from table_tactics.events import EventLog
from table_tactics.state import ScenarioBundle


def test_replay_is_deterministic(tmp_path):
    roster = build_demo_roster()
    state = build_demo_state()
    bundle = ScenarioBundle(roster_name=roster.name, roster_version=roster.version, rng_master_seed=123, initial_state=state)

    log = EventLog()
    rng = random.Random(bundle.rng_master_seed)
    state_after = apply_action(state, roster, MoveAction(actor_id="a", destination=state.units["b"].position), log, rng)
    state_after = apply_action(state_after, roster, AttackAction(actor_id="a", target_id="b"), log, rng)

    # Save and reload bundle
    bundle.event_log = log.to_list()
    serialized = json.dumps(bundle.to_dict())
    bundle_copy = ScenarioBundle.from_dict(json.loads(serialized))

    # Replay events using master seed
    log_copy = EventLog.from_list(bundle_copy.event_log)
    replayed = replay_events(bundle_copy.initial_state, roster, log_copy, seed=bundle_copy.rng_master_seed)

    assert replayed.units.keys() == state_after.units.keys()
    assert replayed.turn == state_after.turn
    assert replayed.phase == state_after.phase
