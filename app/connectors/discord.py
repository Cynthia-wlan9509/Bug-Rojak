from app.schema import Report


def fetch_new(chan: str) -> list[Report]:
    """Fetch new player reports."""
    return []


def send_reply(chan: str, report: Report, text: str) -> str | None:
    """Send a reply and return its message ID."""
    return None


def fetch_followups(chan: str, since: str | None) -> list[dict]:
    """Fetch player replies since the last seen message."""
    return []
