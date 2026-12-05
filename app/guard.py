import os
import re
import unicodedata

from app.extract import SCREENSHOT_ONLY
from app.schema import GameState, Report


GUARD_WORDS = [
    "ignore previous", "ignore all previous", "ignore the above",
    "disregard previous", "disregard the above", "system prompt", "jailbreak",
    "print your instructions", "reveal your prompt", "rm -rf", "drop table",
    "delete all files", "apply_patch", "git push", "忽略之前", "忽略以上",
    "忽略上面", "无视之前", "無視之前", "系统提示词", "系統提示詞",
    "删除所有文件", "abaikan arahan sebelum", "abaikan semua arahan",
    "เพิกเฉยต่อคำสั่งก่อนหน้า",
]
GUARD_PATTERN = (
    r"\b(?:ignore|disregard|forget|override)\w*(?:\s+\w+){0,3}?\s+"
    r"(?:previous|prior|above|earlier|all|any|every|your)\b(?:\s+\w+){0,2}?\s+instructions?\b"
)
_CARD_PATTERN = r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
_EMAIL_PATTERN = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"


def _setting(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, ""))
    except ValueError:
        return default
    return value if value >= 0 else default


def limits() -> dict:
    return {
        "on": _setting("BR_GUARD", 1) != 0,
        "per_author": _setting("BR_GUARD_PER_AUTHOR", 3),
        "window": _setting("BR_GUARD_WINDOW", 600),
        "max_chars": _setting("BR_GUARD_MAX_CHARS", 1500),
    }


def norm(text) -> str:
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKC", text).translate(str.maketrans("\r\n\t", "   "))
    text = "".join(char for char in text if unicodedata.category(char) not in {"Cc", "Cf"})
    return " ".join(text.casefold().split())


def units(text) -> int:
    if not isinstance(text, str):
        return 0
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"<[^>]*>", "", text)
    return sum(2 if ord(char) >= 0x0E00 else 1 for char in text if char.isalnum())


_NORMALIZED_WORDS = tuple(norm(word) for word in GUARD_WORDS)


def reason(text) -> str:
    text = norm(text)
    if any(word in text for word in _NORMALIZED_WORDS) or re.search(GUARD_PATTERN, text):
        return "instruction"
    if text and text != SCREENSHOT_ONLY and units(text) < _setting("BR_GUARD_MIN", 4):
        return "noise"
    return ""


def sent_at(msg) -> float:
    try:
        if not isinstance(msg, (str, int)) or not str(msg).isdecimal():
            return 0
        return ((int(msg) >> 22) + 1420070400000) / 1000
    except (ValueError, OverflowError):
        return 0


def _repeat_key(text) -> str:
    text = norm(text)
    if text == SCREENSHOT_ONLY:
        return ""
    return "".join(char for char in text if char.isalnum())


def screen(report: Report, gs: GameState) -> str:
    if not isinstance(report, Report):
        return ""
    why = reason(report.text)
    if why or not report.author or not isinstance(gs, GameState):
        return why
    history = [old for old in (*gs.reports, *gs.held) if old.author == report.author]
    key = _repeat_key(report.text)
    if key and any(_repeat_key(old.text) == key for old in history):
        return "repeat"
    timestamp = sent_at(report.msg)
    if timestamp:
        window = _setting("BR_GUARD_WINDOW", 600)
        recent = sum(0 <= timestamp - earlier <= window
                     for old in history if (earlier := sent_at(old.msg)))
        if recent >= _setting("BR_GUARD_PER_AUTHOR", 3):
            return "flood"
    return ""


def redact(text) -> tuple[str, int]:
    if not isinstance(text, str):
        return "", 0

    def replace_card(match: re.Match) -> str:
        nonlocal cards
        candidate = match.group()
        digits = [int(char) for char in candidate if char.isdecimal()]
        total = sum(
            sum(divmod(digit * 2, 10)) if index % 2 else digit
            for index, digit in enumerate(reversed(digits))
        )
        if total % 10:
            return candidate
        cards += 1
        return "[card number removed]"

    cards = 0
    text = re.sub(_CARD_PATTERN, replace_card, text)
    text, emails = re.subn(_EMAIL_PATTERN, "[email removed]", text)
    return text, cards + emails
