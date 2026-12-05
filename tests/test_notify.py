import pytest

from app import llm, notify, store
from app.connectors import discord
from app.schema import Code, CodeSpot, Issue, Report


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))


def test_handoff_note():
    reports = [Report(id=str(index), lang=lang, text="Player report", chan="#bugs")
               for index, lang in enumerate(("JA", "EN", "JA"))]
    issue = Issue(id="I-1", pri="P0", title="Lost gems", route="person", reports=reports,
                  code=Code(origin=CodeSpot(file="shop.js", line=12, lines=[])))
    assert notify.handoff_note(issue).splitlines() == [
        "Issue I-1 · P0 · Lost gems",
        "Reports: 3 (JA, EN) · Discord",
        "Likely place: shop.js:12",
        "Money is involved: fix delivery, then decide refunds.",
        'The "fixed" reply to players waits until you mark this fixed.',
    ]
    issue.route = "codex"
    issue.code.origin = None
    lines = notify.handoff_note(issue).splitlines()
    assert len(lines) == 4
    assert lines[2] == "Code: no repository connected, not searched"


def test_drafts_use_current_stage_and_player_language(monkeypatch):
    game = store.load().games["sky"]
    game.replies["JA"] = {"S2": "原因がわかりました。"}
    reports = [
        Report(id="R01", lang="JA", text="Player report", chan=game.chan),
        Report(id="R02", lang="DE", text="Another report", chan=game.chan),
        Report(id="R03", lang="ZH", text="Another report", chan=game.chan),
    ]
    game.reports = [report.model_copy() for report in reports]
    issue = Issue(title="Startup", state=2, reports=reports,
                  code=Code(origin=CodeSpot(file="startup.js", line=1, lines=[])))
    issue.text["2-2"] = "自定义草稿"
    sent = []

    def send_reply(chan, report, text):
        sent.append((chan, report.id, text))
        return "sent-" + report.id

    monkeypatch.setattr(discord, "send_reply", send_reply)
    assert notify.drafts(issue) == [0, 1, 2]
    assert notify.send_all(game, issue) == 3
    assert sent == [
        (game.chan, "R01", "原因がわかりました。"),
        (game.chan, "R02", "We found the cause. A fix is on the way."),
        (game.chan, "R03", "自定义草稿"),
    ]
    assert issue.sent == {"0-2": True, "1-2": True, "2-2": True}
    assert game.reports[0].our_msg == issue.reports[0].our_msg == "sent-R01"
    assert notify.send_all(game, issue) == 0


def test_followup_requires_step_one_and_does_not_replace_unhandled(monkeypatch):
    game = store.load().games["sky"]
    issue = Issue(title="Startup", state=1, reports=[
        Report(id="R01", text="Report", lang="EN", chan=game.chan, msg="original", our_msg="reply"),
    ])
    game.issues.append(issue)
    message = {"id": "feedback", "ref": "reply", "text": "Still happening"}
    assert not notify.take_followup(game, message)
    issue.sent["0-1"] = True
    assert notify.take_followup(game, message)
    assert issue.followup.en == "Still happening"
    assert not notify.take_followup(game, {**message, "ref": "original", "text": "Again"})
    issue.followup.handled = "Added to this issue"
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    monkeypatch.setattr(llm, "ask", lambda prompt: f"Translated: {prompt.splitlines()[-2]}")
    assert notify.take_followup(game, {**message, "ref": "original", "text": "Again"})
    assert issue.followup.en == "Translated: Again"


def test_reply_templates_fill_missing_translations(monkeypatch):
    defaults = notify.reply_templates("JA")
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        return {"S1": "受け取りました。", "S2": "", "S3": 3}

    monkeypatch.setattr(llm, "ask_json", ask)
    assert notify.reply_templates("JA") == {**defaults, "S1": "受け取りました。"}
    assert "ISO 639-1 code is JA" in prompts[0] and "version number 1.4.2" in prompts[0]
