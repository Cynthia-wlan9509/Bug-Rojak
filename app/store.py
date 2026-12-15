import json
import os
from pathlib import Path
from threading import RLock

from app.schema import GameState, State


_lock = RLock()
_root = Path(__file__).resolve().parents[1]


def _path() -> Path:
    return Path(os.getenv("BR_STATE", "state")) / "state.json"


def _empty_state() -> State:
    games = json.loads((_root / "data/games.json").read_text(encoding="utf-8"))
    return State(games={game["id"]: GameState(**game) for game in games})


def load() -> State:
    """Load the saved state."""
    with _lock:
        path = _path()
        if path.exists():
            return State.model_validate_json(path.read_bytes())
        return _empty_state()


def save(state: State) -> None:
    """Save the current state."""
    with _lock:
        path = _path()
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".tmp")
        temp.write_text(state.model_dump_json(exclude_none=True), encoding="utf-8")
        temp.replace(path)


def reset() -> State:
    """Reset game state and save it."""
    with _lock:
        old = load()
        state = _empty_state()
        for field in ("accuracy", "api_key", "api_model", "api_base", "took", "took_for"):
            setattr(state, field, getattr(old, field))
        save(state)
        return state
