from app.schema import Issue, Report


def group(reports: list[Report]) -> list[Issue]:
    """Group reports into issues."""
    raise NotImplementedError


def attach(reports: list[Report], issues: list[Issue]) -> list[Issue]:
    """Attach reports and return any new issues."""
    raise NotImplementedError
