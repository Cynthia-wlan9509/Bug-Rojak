import json
from pathlib import Path

import pytest

from app import llm
from app.codesearch import find_origin
from app.schema import Issue, Report
from app.variants import look_ahead, new_issue, recommend


REPO = Path(__file__).resolve().parents[1] / "demo_game" / "sky-island"


@pytest.fixture
def issues(monkeypatch, tmp_path):
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)

    startup = Issue(id="I-1", title="Black screen right after the logo")
    startup.code.origin = find_origin(startup, REPO)
    battle = Issue(id="I-2", title="Battle screen goes black when a match starts", reports=[
        Report(id="R11", text="Original", en="Battle is black after matching.", chan="sky"),
    ])
    return startup, battle


def test_look_ahead_matches_only_bad_order(issues):
    startup, battle = issues
    assert recommend(startup, REPO) == (
        True, "The same call order appears in other files, so the same mistake is likely elsewhere.",
    )
    variants = look_ahead(startup, REPO, [startup, battle])
    assert [variant.file for variant in variants] == ["battle.js", "guild.js"]
    known, unknown = variants
    assert (known.issue, known.known) == ("I-2", 1)
    assert (unknown.issue, unknown.known) == (None, 0)
    for variant in variants:
        assert variant.on
        assert [line.n for line in variant.lines] == [variant.line - 1, variant.line]
        assert [line.n for line in variant.lines if line.k == "hit"] == [variant.line]

    daily = Issue(title="Daily reward timer resets")
    daily.code.origin = find_origin(daily, REPO)
    assert not recommend(daily, REPO)[0]
    assert look_ahead(daily, REPO, []) == []
    assert new_issue(startup, unknown, REPO).title == "Guild may have the same bug as I-1"


def test_look_ahead_agent_links_and_titles(issues, monkeypatch):
    startup, battle = issues
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    calls = []

    def ask(prompt):
        calls.append(prompt)
        assert '"title"' in prompt.splitlines()[0]
        payload = json.loads(prompt.splitlines()[-1])
        assert payload["issues"] == [
            {"id": "I-2", "title": battle.title, "reports": ["Battle is black after matching."]},
        ]
        assert [entry["function"] for entry in payload["locations"]] == [
            "startMatch", "openGuildHall",
        ]
        return {"variants": [
            {"file": "battle.js", "line": "4.0", "issue": "I-2"},
            {"file": "guild.js", "title": "Guild hall may show a black screen"},
        ]}

    monkeypatch.setattr(llm, "ask_json", ask)
    assert recommend(startup, REPO)[0]
    assert not calls
    known, unknown = look_ahead(startup, REPO, [startup, battle])
    assert (known.file, known.issue, known.known) == ("battle.js", "I-2", 1)
    with pytest.raises(ValueError, match="already has a reported issue"):
        new_issue(startup, known, REPO)
    assert (unknown.file, unknown.issue, unknown.known) == ("guild.js", None, 0)
    created = new_issue(startup, unknown, REPO)
    assert created.title == unknown.title == "Guild hall may show a black screen"
    assert (created.found, created.state, created.ahead, created.route) == ("I-1", 3, "none", "codex")
    assert (created.conf, created.rec, created.reports, created.code.variants) == (0, False, [], [])
    assert created.pattern == "Found by the look-ahead from I-1."
    assert created.code.origin.file == "guild.js"
    assert len(created.code.origin.lines) == 5
    assert len(calls) == 1
