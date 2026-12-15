import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import agentfix, llm, server
from app.schema import CodeSpot, Issue


@pytest.fixture
def deploy_client(monkeypatch, tmp_path):
    for name in (
        "DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY",
        "BR_API_MODEL", "BR_RATE_LIMIT", "BR_WRITE_RATE_LIMIT", "BR_REPO_LOCK",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    with TestClient(server.app) as client:
        yield client


def test_health_endpoint_reports_status_and_mode(deploy_client, monkeypatch):
    res = deploy_client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["mode"] == "mock"
    assert body["games"] == 2
    assert body["state_writable"] is True
    assert body["repo_locked"] is False

    monkeypatch.setenv("BR_REPO_LOCK", "1")
    monkeypatch.setenv("BR_MOCK", "0")
    body2 = deploy_client.get("/health").json()
    assert body2["mode"] == "live"
    assert body2["repo_locked"] is True


def test_rate_limit_blocks_excess_and_exempts_health(deploy_client, monkeypatch):
    monkeypatch.setenv("BR_RATE_LIMIT", "3")
    monkeypatch.setenv("BR_WRITE_RATE_LIMIT", "2")
    headers = {"X-Forwarded-For": "203.0.113.42"}

    assert deploy_client.get("/api/state", headers=headers).status_code == 200
    assert deploy_client.get("/api/state", headers=headers).status_code == 200
    assert deploy_client.get("/api/state", headers=headers).status_code == 200
    blocked = deploy_client.get("/api/state", headers=headers)
    assert blocked.status_code == 429
    assert int(blocked.headers["Retry-After"]) >= 1
    assert "Too many requests" in blocked.json()["detail"]

    # Health check remains exempt even when IP is rate-limited.
    assert deploy_client.get("/health", headers=headers).status_code == 200
    # Different IP is unaffected.
    assert deploy_client.get("/api/state", headers={"X-Forwarded-For": "198.51.100.7"}).status_code == 200


def test_shot_endpoint_serves_valid_png_and_rejects_traversal(deploy_client):
    ok = deploy_client.get("/api/shots/sky/R05.png")
    assert ok.status_code == 200
    assert ok.headers["content-type"] == "image/png"
    assert ok.content[:8] == b"\x89PNG\r\n\x1a\n"

    assert deploy_client.get("/api/shots/sky/missing.png").status_code == 404
    assert deploy_client.get("/api/shots/unknown/R05.png").status_code == 404
    assert deploy_client.get("/api/shots/sky/..%2Fanswers.json").status_code == 404


def test_api_fix_fallback_applies_isolated_branch_patch(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "0")
    monkeypatch.setenv("BR_STATE", str(tmp_path / "state"))

    demo = Path(__file__).resolve().parents[1] / "demo_game" / "sky-island"
    repo = tmp_path / "source"
    shutil.copytree(demo, repo)
    work = tmp_path / "state" / "work" / "sky"
    issue = Issue(id="I-2", title="Black screen after the logo")
    spots = [CodeSpot(file="startup.js", line=4, lines=[])]

    llm.set_agent("api", "test-key", "gpt-test")
    try:
        original = (repo / "startup.js").read_text(encoding="utf-8")
        patched = original.replace(
            'export function afterLogo() {\n  showScene("home");\n  assets.load("home");',
            'export async function afterLogo() {\n  await assets.load("home");\n  showScene("home");',
        )
        prompts = []

        def fake_ask_json(prompt, images=[]):
            prompts.append(prompt)
            return {
                "summary": "Await asset loading before showing the home scene.",
                "files": {"startup.js": patched},
            }

        monkeypatch.setattr(llm, "ask_json", fake_ask_json)
        fix = agentfix.run_fix(issue, spots, repo, work)
        assert len(prompts) == 1
        assert fix.branch == "codex/fix-I-2"
        assert fix.summary == "Await asset loading before showing the home scene."
        assert any(line.k == "add" and 'await assets.load("home");' in line.t for line in fix.diff)
        # Original source repository remains untouched.
        assert (repo / "startup.js").read_text(encoding="utf-8") == original
    finally:
        llm.set_agent(None)
