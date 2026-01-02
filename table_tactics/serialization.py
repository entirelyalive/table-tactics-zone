from __future__ import annotations

import json
from pathlib import Path
from typing import Union

from .events import EventLog
from .state import ScenarioBundle


PathLike = Union[str, Path]


def save_bundle(bundle: ScenarioBundle, path: PathLike) -> None:
    data = bundle.to_dict()
    path_obj = Path(path)
    path_obj.write_text(json.dumps(data, indent=2))


def load_bundle(path: PathLike) -> ScenarioBundle:
    path_obj = Path(path)
    data = json.loads(path_obj.read_text())
    bundle = ScenarioBundle.from_dict(data)
    return bundle


def write_event_log(log: EventLog, path: PathLike) -> None:
    Path(path).write_text(json.dumps(log.to_list(), indent=2))


def read_event_log(path: PathLike) -> EventLog:
    return EventLog.from_list(json.loads(Path(path).read_text()))
