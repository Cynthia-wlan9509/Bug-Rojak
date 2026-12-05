from app.schema import CodeSpot, Fix, Issue


def run_fix(issue: Issue, spots: list[CodeSpot], repo_dir, work_dir) -> Fix:
    """Prepare a fix for the selected locations."""
    raise NotImplementedError


def approve(issue: Issue, work_dir) -> None:
    """Approve the proposed fix."""
    raise NotImplementedError


def reject(issue: Issue, work_dir) -> None:
    """Reject the proposed fix."""
    raise NotImplementedError
