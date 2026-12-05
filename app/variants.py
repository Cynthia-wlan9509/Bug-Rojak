from app.schema import Issue, Variant


def recommend(issue: Issue, repo_dir) -> tuple[bool, str]:
    """Recommend whether to search for similar issues."""
    raise NotImplementedError


def look_ahead(issue: Issue, repo_dir, issues: list[Issue]) -> list[Variant]:
    """Find similar code locations."""
    raise NotImplementedError


def new_issue(issue: Issue, variant: Variant, repo_dir) -> Issue:
    """Create an issue from a newly found location."""
    raise NotImplementedError
