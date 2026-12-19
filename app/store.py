import json
import os
from pathlib import Path
from threading import RLock

from app.schema import GameState, State


_lock = RLock()
_root = Path(__file__).resolve().parents[1]


def _path() -> Path:
    return Path(os.getenv("BR_STATE", "state")) / "state.json"


def extras_on() -> bool:
    """Offline demo extras (Dilee ERP workspace, SWLink page) are only on when the launcher asks."""
    return os.getenv("BR_OFFLINE_EXTRAS") == "1"


def game_list() -> list[dict]:
    games = json.loads((_root / "data/games.json").read_text(encoding="utf-8"))
    if extras_on():
        games = json.loads((_root / "data/games-extra.json").read_text(encoding="utf-8")) + games
    return games


def _empty_state() -> State:
    games = game_list()
    return State(cur=games[0]["id"], games={game["id"]: GameState(**game) for game in games})


def load() -> State:
    """Load the saved state."""
    with _lock:
        path = _path()
        if not path.exists():
            return _empty_state()
        state = State.model_validate_json(path.read_bytes())
        if extras_on():
            order = [game["id"] for game in game_list()]
            missing = {game["id"]: GameState(**game) for game in game_list() if game["id"] not in state.games}
            merged = {**state.games, **missing}
            state.games = {key: merged[key] for key in order if key in merged} | {
                key: value for key, value in merged.items() if key not in order}
        return state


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
