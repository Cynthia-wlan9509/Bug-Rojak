import json
import os

import httpx
import pytest

from app.connectors import discord
from app.schema import Report


CHAN = "#sky-island-bugs"
URL = "https://discord.com/api/v10/channels/123/messages"


@pytest.fixture
def transport(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))

    def unexpected(*args, **kwargs):
        pytest.fail("Unexpected Discord HTTP request.")

    monkeypatch.setattr(httpx, "get", unexpected)
    monkeypatch.setattr(httpx, "post", unexpected)

    def install(handler):
        monkeypatch.setenv("DISCORD_BOT_TOKEN", "test-token")
        monkeypatch.setenv("DISCORD_CHANNELS", json.dumps({CHAN: "123"}))

        def respond(request):
            assert request.headers["Authorization"] == "Bot test-token"
            assert str(request.url.copy_with(query=None)) == URL
            return handler(request)

        def get(url, **kwargs):
            with httpx.Client(transport=httpx.MockTransport(respond)) as client:
                return client.get(url, **kwargs)

        def post(url, **kwargs):
            with httpx.Client(transport=httpx.MockTransport(respond)) as client:
                return client.post(url, **kwargs)

        monkeypatch.setattr(httpx, "get", get)
        monkeypatch.setattr(httpx, "post", post)

    return install


def _message(message_id, text="", *, bot=False, reply_to=None, attachments=None):
    message = {
        "id": str(message_id),
        "author": {"bot": bot},
        "content": text,
        "attachments": attachments or [],
        "type": 19 if reply_to else 0,
    }
    if reply_to:
        message["message_reference"] = {"message_id": str(reply_to)}
    return message


def _report(msg=None):
    return Report(id="R06", chan=CHAN, text="Black screen.", msg=msg)


def test_without_token_is_a_no_op(transport, monkeypatch):
    monkeypatch.setenv("DISCORD_CHANNELS", "not JSON")
    assert discord.fetch_new(CHAN) == []
    assert discord.send_reply(CHAN, _report("10001"), "Thanks.") is None
    assert discord.fetch_followups(CHAN, "10000") == []


def test_fetch_new_requests_recent_messages_and_filters(transport):
    def handle(request):
        assert request.method == "GET"
        assert dict(request.url.params) == {"limit": "50"}
        return httpx.Response(200, json=[
            _message(10006, "Bot text", bot=True),
            _message(10005, "Player follow-up", reply_to=10001),
            _message(10004, "", attachments=[{"id": "7"}]),
            _message(10003, "  Original text.  "),
            _message(10002),
            _message(10001, "An older report."),
        ])

    transport(handle)
    reports = discord.fetch_new(CHAN)
    assert [(r.id, r.msg, r.text, r.lang, r.chan) for r in reports] == [
        ("D0001", "10001", "An older report.", "", CHAN),
        ("D0003", "10003", "  Original text.  ", "", CHAN),
    ]


@pytest.mark.parametrize(("messages", "missing_intent"), [
    ([], False),
    ([_message(10002, bot=True)], False),
    ([{**_message(10002), "type": 7}], False),
    ([_message(10002, attachments=[{"id": "7"}])], False),
    ([_message(10002), _message(10001, "Bot text", bot=True)], True),
])
def test_fetch_new_detects_missing_message_content_only_with_player_messages(
    transport, messages, missing_intent
):
    transport(lambda request: httpx.Response(200, json=messages))
    if missing_intent:
        with pytest.raises(RuntimeError) as error:
            discord.fetch_new(CHAN)
        assert str(error.value) == "Discord returned messages without text. Turn on Message Content Intent for the bot."
    else:
        assert discord.fetch_new(CHAN) == []


@pytest.mark.parametrize("msg", ["10001", None])
def test_send_reply_uses_message_reference_or_player_prefix(transport, msg):
    def handle(request):
        assert request.method == "POST"
        body = json.loads(request.content)
        assert body["allowed_mentions"] == {"parse": []}
        if msg:
            assert body["content"] == "Thanks."
            assert body["message_reference"] == {"message_id": msg}
        else:
            assert body["content"] == "Player R06: Thanks."
            assert "message_reference" not in body
        return httpx.Response(200, json={"id": "10021"})

    transport(handle)
    assert discord.send_reply(CHAN, _report(msg), "Thanks.") == "10021"


@pytest.mark.parametrize("since", ["10002", None])
def test_followups_filter_replies_and_return_in_cursor_order(transport, since):
    def handle(request):
        assert request.method == "GET"
        expected = {"limit": "100", "after": since} if since else {"limit": "20"}
        assert dict(request.url.params) == expected
        return httpx.Response(200, json=[
            _message(10006, "Newest follow-up", reply_to=10001),
            _message(10005, "Bot reply", reply_to=10004, bot=True),
            _message(10004, "New report"),
            _message(10003, "First follow-up", reply_to=10001),
            _message(10002, "Old follow-up", reply_to=10001),
        ])

    transport(handle)
    followups = discord.fetch_followups(CHAN, since)
    expected = [
        {"id": "10003", "ref": "10001", "text": "First follow-up"},
        {"id": "10006", "ref": "10001", "text": "Newest follow-up"},
    ]
    if since is None:
        expected.insert(0, {"id": "10002", "ref": "10001", "text": "Old follow-up"})
    assert followups == expected


def test_followups_paginate_a_full_after_result(transport):
    calls = []

    def handle(request):
        params = dict(request.url.params)
        calls.append(params)
        if "before" in params:
            page = [_message(10001, "Old follow-up", reply_to=9000), _message(10000)]
        else:
            page = [_message(msg, "Follow-up", reply_to=9000) for msg in range(10101, 10001, -1)]
        return httpx.Response(200, json=page)

    transport(handle)
    followups = discord.fetch_followups(CHAN, "10000")
    assert [int(row["id"]) for row in followups] == list(range(10001, 10102))
    assert calls == [
        {"after": "10000", "limit": "100"},
        {"limit": "100"},
        {"before": "10002", "limit": "100"},
    ]


def test_send_failure_exposes_discord_error(transport):
    transport(lambda request: httpx.Response(403, json={"message": "Missing Access"}))
    with pytest.raises(RuntimeError, match="Discord HTTP 403: Missing Access"):
        discord.send_reply(CHAN, _report(), "Thanks.")


def test_token_requires_a_configured_channel(transport, monkeypatch):
    monkeypatch.setenv("DISCORD_BOT_TOKEN", "test-token")
    monkeypatch.setenv("DISCORD_CHANNELS", "[]")
    with pytest.raises(ValueError, match="DISCORD_CHANNELS must be a JSON object"):
        discord.fetch_new(CHAN)
    monkeypatch.setenv("DISCORD_CHANNELS", "{}")
    with pytest.raises(ValueError, match="no valid channel ID"):
        discord.fetch_followups(CHAN, None)


def test_fetch_new_sets_author_and_omits_shot(transport, monkeypatch):
    for name in os.environ.copy():
        if name.startswith("BR_GUARD") or name == "BR_BUDGET":
            monkeypatch.delenv(name)
    message = _message(10001, "Black screen after the logo",
                       attachments=[{"id": "7", "filename": "screen.png"}])
    message["author"]["id"] = "12345"
    transport(lambda request: httpx.Response(200, json=[message]))
    report, = discord.fetch_new(CHAN)
    assert report.author == "12345"
    assert "shot" not in report.model_dump(exclude_none=True)
