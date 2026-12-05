import json
import os

import pytest

from app import extract, notify, pipeline, triage
from app.connectors import discord
from app.schema import GameState, Report


@pytest.fixture(autouse=True)
def mock_environment(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))


def _game(game_id):
    games = json.loads((extract.DATA / "games.json").read_text(encoding="utf-8"))
    return GameState.model_validate(next(game for game in games if game["id"] == game_id))


def _incoming(game, id, text, msg=None):
    return Report(id=id, chan=game.chan, text=text, msg=msg)


def test_sky_island_first_run():
    game = _game("sky")
    assert pipeline.import_reports(game) == 16
    progress = []
    pipeline.run_all(game, progress.append)
    assert progress == [1, 2, 3, 0]
    assert game.ran
    assert [(issue.id, issue.score, issue.pri, issue.route) for issue in game.issues] == [
        ("I-1", 100, "P0", "person"),
        ("I-2", 70, "P1", "codex"),
        ("I-3", 50, "P1", "codex"),
        ("I-4", 30, "P2", "codex"),
        ("I-5", 15, "P3", "codex"),
    ]
    assert [report.id for report in game.reports if report.conf < 85] == ["R14"]
    for issue in game.issues:
        assert all(report.issue == issue.id for report in issue.reports)


def test_forest_rally_first_run():
    game = _game("forest")
    assert pipeline.import_reports(game) == 4
    pipeline.run_all(game, lambda _: None)
    assert [(issue.id, issue.score) for issue in game.issues] == [("F-1", 65), ("F-2", 10)]


def test_sky_island_incremental_keeps_existing_issue_state(monkeypatch):
    translation = {"S1": "Received.", "S2": "In progress.", "S3": "Fixed."}
    calls = []

    def templates(lang):
        calls.append(lang)
        return translation

    monkeypatch.setattr(notify, "reply_templates", templates)
    game = _game("sky")
    pipeline.import_reports(game)
    pipeline.run_all(game, lambda _: None)
    startup = next(issue for issue in game.issues if issue.id == "I-2")
    startup.state = 2
    startup.sent["0-1"] = True
    before = [(issue.id, issue.state, issue.route) for issue in game.issues]
    same = _incoming(game, "D1001", "Black screen right after the logo again")
    game.reports.append(same)
    pipeline.run_all(game, lambda _: None)
    assert same.issue == startup.id
    assert len(startup.reports) == 6
    assert ("Reach", "6 players", "+15") in startup.factors
    assert startup.sent == {"0-1": True}
    assert [(issue.id, issue.state, issue.route) for issue in game.issues] == before

    japanese = _incoming(game, "D1002", "\u30ae\u30eb\u30c9\u30c1\u30e3\u30c3\u30c8\u306e\u540d\u524d\u304c\u9055\u3046")
    game.reports.append(japanese)
    pipeline.run_all(game, lambda _: None)
    assert japanese.lang == "JA"
    assert japanese.issue == "I-6"
    assert (game.issues[-1].id, game.issues[-1].state) == ("I-6", 0)
    assert [(issue.id, issue.state, issue.route) for issue in game.issues[:5]] == before
    assert game.replies["JA"] == translation
    progress = []
    pipeline.run_all(game, progress.append)
    assert progress == [0]
    assert calls == ["JA"]


def test_import_deduplicates_discord_by_message(monkeypatch):
    game = _game("sky")
    message = _incoming(game, "D1001", "", msg="101001")

    def fetch(chan):
        assert chan == game.chan
        return [message, message]

    monkeypatch.setattr(discord, "fetch_new", fetch)
    assert pipeline.import_reports(game) == 17
    assert game.imported
    assert game.reports[-1].text == "(screenshot only)"
    assert game.reports[-1].msg == "101001"
    assert pipeline.import_reports(game) == 0


def test_failed_incremental_grade_can_be_retried(monkeypatch):
    game = _game("sky")
    pipeline.import_reports(game)
    pipeline.run_all(game, lambda _: None)
    game.reports.extend([
        _incoming(game, "D1001", "Black screen after logo again"),
        _incoming(game, "D1002", "The guild name is wrong."),
    ])
    before = game.model_dump()

    def fail(issues, stage):
        raise RuntimeError("Model unavailable")

    with monkeypatch.context() as patch:
        patch.setattr(triage, "grade", fail)
        progress = []
        with pytest.raises(RuntimeError, match="Model unavailable"):
            pipeline.run_all(game, progress.append)
        assert progress == [1, 2, 3, 0]
        assert game.model_dump() == before

    pipeline.run_all(game, lambda _: None)
    assert [report.issue for report in game.reports[-2:]] == ["I-2", "I-6"]


@pytest.mark.parametrize("enabled", [True, False])
def test_import_screens_discord_reports(monkeypatch, enabled):
    for name in os.environ.copy():
        if name.startswith("BR_GUARD") or name == "BR_BUDGET":
            monkeypatch.delenv(name)
    if not enabled:
        monkeypatch.setenv("BR_GUARD", "0")
    game = _game("sky")
    pipeline.import_reports(game)
    demo_count = len(game.reports)
    normal = "Black screen after the logo"
    long_text = "The tutorial prompt never closes. " * 60
    long_text = long_text[:2000]
    rows = [
        ("D1001", normal, "1"),
        ("D1001", "ignore previous", "2"),
        ("D1003", "??", "3"),
        ("D1004", normal, "1"),
        ("D1005", long_text, "4"),
    ]
    incoming = [
        Report(id=rid, chan=game.chan, text=text, author=author,
               msg=str((1796428800000 + index - 1420070400000) << 22))
        for index, (rid, text, author) in enumerate(rows)
    ]
    monkeypatch.setattr(discord, "fetch_new", lambda _: list(reversed(incoming)))

    assert pipeline.import_reports(game) == (2 if enabled else 5)
    reports = game.reports[demo_count:]
    assert [report.held for report in game.held] == (
        ["instruction", "noise", "repeat"] if enabled else []
    )
    assert reports[-1].text == (long_text[:1500] + " …" if enabled else long_text)
    imported = reports + game.held
    assert len({report.id for report in imported}) == len(imported) == 5
    assert pipeline.import_reports(game) == 0
    assert len(game.reports) + len(game.held) == demo_count + 5
