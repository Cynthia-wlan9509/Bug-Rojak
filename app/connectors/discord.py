import json
import os

import httpx

from app.schema import Report


_API = "https://discord.com/api/v10"
_TIMEOUT = 10.0


def _connection(chan: str) -> tuple[str, dict[str, str]] | None:
    token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
    if not token:
        return None

    try:
        channels = json.loads(os.getenv("DISCORD_CHANNELS") or "{}")
    except json.JSONDecodeError as exc:
        raise ValueError("DISCORD_CHANNELS must be a JSON object mapping names to channel IDs.") from exc
    if not isinstance(channels, dict):
        raise ValueError("DISCORD_CHANNELS must be a JSON object mapping names to channel IDs.")
    channel_id = str(channels.get(chan, ""))
    if not channel_id.isascii() or not channel_id.isdecimal() or int(channel_id) == 0:
        raise ValueError(f"DISCORD_CHANNELS has no valid channel ID for {chan}.")
    return f"{_API}/channels/{channel_id}/messages", {"Authorization": f"Bot {token}"}


def _response_json(response: httpx.Response):
    if not response.is_success:
        try:
            error = response.json()
        except ValueError:
            error = {}
        message = error.get("message") if isinstance(error, dict) else None
        raise RuntimeError(f"Discord HTTP {response.status_code}: {message or response.reason_phrase}")
    return response.json()


def _is_player(message: dict) -> bool:
    return message.get("type", 0) in (0, 19) and not (
        (message.get("author") or {}).get("bot") or message.get("webhook_id")
    )


def _reply_target(message: dict) -> str | None:
    reference = message.get("message_reference") or {}
    if message.get("type", 19) != 19 or reference.get("type", 0) != 0:
        return None
    target = reference.get("message_id")
    return str(target) if target else None


def fetch_new(chan: str) -> list[Report]:
    """Fetch new player reports."""
    connection = _connection(chan)
    if connection is None:
        return []
    url, headers = connection
    messages = _response_json(httpx.get(url, headers=headers, params={"limit": 50}, timeout=_TIMEOUT))
    players = [message for message in messages if _is_player(message)]
    if players and all(not message.get("content") and not message.get("attachments") for message in players):
        raise RuntimeError("Discord returned messages without text. Turn on Message Content Intent for the bot.")

    reports = []
    for message in reversed(players):
        text = message.get("content") or ""
        if not text.strip() or _reply_target(message) is not None:
            continue
        msg = str(message["id"])
        author = (message.get("author") or {}).get("id")
        reports.append(Report(
            id=f"D{msg[-4:]}", text=text, lang="", msg=msg, chan=chan,
            author=str(author) if author is not None else "",
        ))
    return reports


def send_reply(chan: str, report: Report, text: str) -> str | None:
    """Send a reply and return its message ID."""
    connection = _connection(chan)
    if connection is None:
        return None
    url, headers = connection
    payload = {"content": text, "allowed_mentions": {"parse": []}}
    if report.msg:
        payload["message_reference"] = {"message_id": report.msg}
    else:
        payload["content"] = f"Player {report.id}: {text}"
    response = _response_json(httpx.post(url, headers=headers, json=payload, timeout=_TIMEOUT))
    return str(response["id"])


def _messages_since(url, headers, since):
    if since is None:
        response = httpx.get(url, headers=headers, params={"limit": 20}, timeout=_TIMEOUT)
        return _response_json(response)

    boundary = int(since)
    limit = 100
    response = httpx.get(url, headers=headers, params={"after": since, "limit": limit}, timeout=_TIMEOUT)
    page = _response_json(response)
    if len(page) < limit:
        return [message for message in page if int(message["id"]) > boundary]

    # Walk from the newest page so a full "after" result cannot hide older replies.
    messages = []
    params = {"limit": limit}
    while True:
        page = _response_json(httpx.get(url, headers=headers, params=params, timeout=_TIMEOUT))
        messages.extend(message for message in page if int(message["id"]) > boundary)
        if len(page) < limit:
            break
        oldest = min(int(message["id"]) for message in page)
        if oldest <= boundary:
            break
        params["before"] = str(oldest)
    return messages


def fetch_followups(chan: str, since: str | None) -> list[dict]:
    """Fetch player replies since the last seen message."""
    connection = _connection(chan)
    if connection is None:
        return []
    url, headers = connection
    messages = _messages_since(url, headers, since)
    followups = []
    for message in sorted(messages, key=lambda message: int(message["id"])):
        if _is_player(message) and (target := _reply_target(message)) is not None:
            followups.append({"id": str(message["id"]), "ref": target, "text": message.get("content") or ""})
    return followups
