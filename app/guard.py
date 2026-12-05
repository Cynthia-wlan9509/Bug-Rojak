GUARD_WORDS: list[str] = []
GUARD_PATTERN = r"(?!)"


def norm(text):
    return text


def units(text) -> int:
    return 99


def reason(text) -> str:
    return ""


def sent_at(msg) -> float:
    return 0


def screen(report, gs) -> str:
    return ""


def limits() -> dict:
    return {"on": False, "per_author": 3, "window": 600, "max_chars": 1500}


def redact(text):
    return text, 0
