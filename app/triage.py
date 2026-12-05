from app.schema import Issue


def grade(issues: list[Issue], stage: str, origin: Issue | None = None) -> None:
    """Grade and route issues."""
    raise NotImplementedError


def recount(issue: Issue, stage: str) -> None:
    """Recalculate the issue score."""
    raise NotImplementedError
