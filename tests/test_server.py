import re
from pathlib import Path
from threading import Event
from time import monotonic, sleep

import pytest
from fastapi.testclient import TestClient

from app import llm, pipeline, server, store
from app.schema import Issue, Report


@pytest.fixture
def client(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    with TestClient(server.app) as client:
        yield client


def test_initial_state_and_agent(client):
    state = client.get("/api/state").json()
    assert list(state["eta"]) == ["import", "run", "sort", "find-code", "look-ahead", "fix", "send", "agent"]
    assert state["cur"] == "sky" and state["agent"] is None
    assert [(game["id"], game["files"]) for game in state["games"]] == [("sky", 9), ("forest", 4)]
    response = client.post("/api/agent", json={"agent": "api"})
    assert response.status_code == 400 and response.json()["detail"] == "Enter an API key first."
    assert client.get("/api/state").json() == state
    response = client.post("/api/agent", json={"agent": "api", "key": "private-example", "model": "example"})
    assert response.status_code == 200
    assert "private-example" not in response.text
    assert response.json()["api"] == {"key": True, "model": "example"}
    assert client.post("/api/reset").json()["api"] == response.json()["api"]


def test_agent_failure_restores_previous_choice(client, monkeypatch):
    assert client.post("/api/agent", json={"agent": "desktop"}).status_code == 200
    monkeypatch.setenv("BR_MOCK", "0")
    selected = []
    monkeypatch.setattr(llm, "set_agent", lambda *args: selected.append(args))

    def fail_check():
        raise RuntimeError("Connection refused.")

    monkeypatch.setattr(llm, "check", fail_check)
    before = client.get("/api/state").json()
    response = client.post("/api/agent", json={"agent": "api", "key": "secret", "model": "example"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Could not reach the API : Connection refused."
    assert selected == [("api", "secret", "example"), ("desktop", None, None)]
    assert client.get("/api/state").json() == before


def test_first_round_guards(client):
    game = server.state.games["sky"]
    game.issues = [
        Issue(id="I-1", title="Pending", state=0),
        Issue(id="I-2", title="Merged", state=1, route="codex"),
        Issue(id="I-3", title="Located", state=2, route="codex"),
    ]

    def denied(path, detail=None):
        before = client.get("/api/state").json()
        response = client.post(path)
        assert response.status_code == 400
        if detail:
            assert response.json()["detail"] == detail
        assert client.get("/api/state").json() == before

    denied("/api/games/sky/import", "Connect a channel first.")
    denied("/api/games/sky/run", "There are no reports yet. Import first.")
    game.imported = True
    denied("/api/games/sky/run", "Choose an agent first.")
    client.post("/api/agent", json={"agent": "desktop"})
    game.ran = True
    denied("/api/games/sky/run", "Nothing new to sort.")
    denied("/api/issues/I-2/merge")
    denied("/api/issues/I-1/handoff")
    denied("/api/issues/I-3/handoff")
    client.post("/api/games/sky/repo")
    denied("/api/issues/I-2/handoff")
    for field in ("running", "working"):
        game.running = int(field == "running")
        game.issues[0].working = 1 if field == "working" else None
        for path in ("/api/games/sky/run", "/api/games/sky/import", "/api/games/forest/open", "/api/reset"):
            denied(path)
    assert client.post("/api/games/unknown/open").status_code == 404
    assert client.post("/api/issues/unknown/merge").status_code == 404


def wait_for_run(client):
    deadline = monotonic() + 5
    while monotonic() < deadline:
        result = client.get("/api/state")
        if not result.json()["running"]:
            return result
        sleep(.01)
    pytest.fail("Background run did not finish.")


def test_background_run_and_handoff(client, monkeypatch):
    started, finish = Event(), Event()
    report = Report(id="R01", lang="EN", text="Screen is black.", chan="#bugs",
                    mock_en="private-fixture", msg="private-message", our_msg="private-reply")

    def import_reports(game):
        game.imported = True
        game.reports.append(report)
        return 1

    def run_all(game, progress):
        progress(2)
        started.set()
        assert finish.wait(5)
        report.issue = "I-1"
        game.issues = [Issue(id="I-1", title="Black screen", pri="P1", score=70,
                             route="codex", reports=[report])]
        game.ran = True
        progress(0)

    monkeypatch.setattr(pipeline, "import_reports", import_reports)
    monkeypatch.setattr(pipeline, "run_all", run_all)
    assert client.post("/api/games/sky/channel").status_code == 200
    assert client.post("/api/agent", json={"agent": "desktop"}).status_code == 200
    assert client.post("/api/games/sky/import").json()["reports"][0]["id"] == "R01"
    try:
        response = client.post("/api/games/sky/run")
        assert response.json()["running"] == 1
        assert started.wait(5)
        assert store.load().games["sky"].running == 2
    finally:
        finish.set()
    result = wait_for_run(client)
    assert result.json()["reports"][0]["issue"] == "I-1"
    assert "private-" not in result.text
    assert client.post("/api/issues/I-1/merge").json()["issues"][0]["state"] == 1
    issue = client.post("/api/issues/I-1/handoff").json()["issues"][0]
    assert issue["state"] == 4 and issue["manual"]
    assert "Code: no repository connected, not searched" in issue["handoff"]
    assert client.post("/api/games/forest/open").json()["reports"] == []


def test_pipeline_exceptions(client, monkeypatch):
    def fail_import(game):
        game.imported = True
        raise RuntimeError("Import failed.")

    def fail_run(game, progress):
        try:
            progress(2)
            raise RuntimeError("Grouping failed.")
        finally:
            progress(0)

    monkeypatch.setattr(pipeline, "import_reports", fail_import)
    monkeypatch.setattr(pipeline, "run_all", fail_run)
    before = client.post("/api/games/sky/channel").json()
    failed = client.post("/api/games/sky/import")
    assert failed.status_code == 400
    assert failed.json()["detail"] == "Could not import reports : Import failed."
    assert client.get("/api/state").json() == before

    client.post("/api/agent", json={"agent": "desktop"})
    server.state.games["sky"].imported = True
    assert client.post("/api/games/sky/run").json()["running"] == 1
    result = wait_for_run(client).json()
    assert result["error"] == "Could not sort reports : Grouping failed."
    assert store.load().games["sky"].error == result["error"]


def test_round_one_javascript_is_utf8(client):
    source = (Path(__file__).resolve().parents[1] / "app/static/app.js").read_text(encoding="utf-8")
    assert "收件箱" in source and "→ Person" in source
    assert "? Person" not in source
    assert not re.search(r"""(?<!\s)\?\?(?=["'\s])|\?\?(?=["'])""", source)
