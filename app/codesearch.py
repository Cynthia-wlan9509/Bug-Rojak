from app.schema import CodeSpot, Issue


def find_origin(issue: Issue, repo_dir) -> CodeSpot | None:
    """Locate the code associated with the issue."""
    raise NotImplementedError
