from app.schema import GameState


def import_reports(gs: GameState) -> int:
    """Import reports for the current game."""
    raise NotImplementedError


def run_all(gs: GameState, progress) -> None:
    """Read, group, and grade reports."""
    raise NotImplementedError
