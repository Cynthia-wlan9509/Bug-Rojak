from app.schema import GameState, Issue


def handoff_note(issue: Issue) -> str:
    """Write an engineering handoff."""
    languages = ", ".join(dict.fromkeys(report.lang for report in issue.reports))
    origin = issue.code.origin
    lines = [
        f"Issue {issue.id} · {issue.pri} · {issue.title}",
        f"Reports: {len(issue.reports)} ({languages}) · Discord",
        f"Likely place: {origin.file}:{origin.line}" if origin else
        "Code: no repository connected, not searched",
    ]
    if issue.route == "person":
        lines.append("Money is involved: fix delivery, then decide refunds.")
    lines.append('The "fixed" reply to players waits until you mark this fixed.')
    return "\n".join(lines)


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
