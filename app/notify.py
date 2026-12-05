from app.schema import GameState, Issue


def handoff_note(issue: Issue) -> str:
    """Write an engineering handoff."""
    raise NotImplementedError


def stage_of(issue: Issue) -> int:
    """Determine the reply stage."""
    raise NotImplementedError


def drafts(issue: Issue) -> list[int]:
    """List players with drafts."""
    raise NotImplementedError


def send(gs: GameState, issue: Issue, player: int, stage: int) -> None:
    """Send a reply to one player."""
    raise NotImplementedError


def send_all(gs: GameState, issue: Issue) -> int:
    """Send all pending replies."""
    raise NotImplementedError


def take_followup(gs: GameState, message: dict) -> bool:
    """Record a follow-up if it matches a reply."""
    raise NotImplementedError


def reply_templates(lang: str) -> dict:
    """Return reply templates for a language."""
    raise NotImplementedError
