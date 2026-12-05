import json
from pathlib import Path

from app import llm
from app.codesearch import find_origin
from app.schema import Issue, Report


REPO = Path(__file__).resolve().parents[1] / "demo_game" / "sky-island"


def test_find_origin_startup(monkeypatch, tmp_path):
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)

    origin = find_origin(Issue(title="Black screen right after the logo"), REPO)
    assert origin.file == "startup.js"
    assert len(origin.lines) == 5
    assert [line.n for line in origin.lines] == list(range(origin.line - 2, origin.line + 3))
    assert [line.t.strip() for line in origin.lines if line.k == "hit"] == ['showScene("home");']
    assert find_origin(Issue(title="Unrelated problem"), REPO) is None


def test_find_origin_agent_normalizes_location(monkeypatch, tmp_path):
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    calls = []

    def ask(prompt):
        calls.append(prompt)
        payload = json.loads(prompt.splitlines()[-1])
        assert payload["reports"] == ["The logo fades to black."]
        assert set(payload["files"]) == {path.name for path in REPO.iterdir()}
        return {"file": "startup.js", "line": "4.5", "hits": "5", "extra": True}

    monkeypatch.setattr(llm, "ask_json", ask)
    issue = Issue(title="Black screen", reports=[
        Report(id="R06", text="Original", en="The logo fades to black.", chan="sky"),
    ])
    origin = find_origin(issue, REPO)
    assert origin.line == 4
    assert [line.n for line in origin.lines if line.k == "hit"] == [4, 5]
    assert len(calls) == 1
