from app.schema import State


def load() -> State:
    """Load the saved state."""
    raise NotImplementedError


def save(state: State) -> None:
    """Save the current state."""
    raise NotImplementedError


def reset() -> State:
    """Reset game state and save it."""
    raise NotImplementedError
