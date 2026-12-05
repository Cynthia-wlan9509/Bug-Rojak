import json
from pathlib import Path

from app import llm
from app.codesearch import feature_map, file_links, find_origin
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


def _stub_code_search(monkeypatch, responses):
    monkeypatch.setenv("BR_MOCK", "1")
    for name in (
        "BR_STATE", "DISCORD_BOT_TOKEN", "DISCORD_CHANNELS",
        "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    replies = iter(responses)
    payloads = []

    def ask(prompt):
        payloads.append(json.loads(prompt.splitlines()[-1]))
        return next(replies)

    monkeypatch.setattr(llm, "ask_json", ask)
    return payloads


def test_feature_map_demo_and_missing_repo(monkeypatch, tmp_path):
    monkeypatch.delenv("BR_MAP_MIN", raising=False)
    calls = _stub_code_search(monkeypatch, [])
    entries = feature_map(REPO)
    assert [entry["file"] for entry in entries] == sorted(path.name for path in REPO.iterdir())
    startup = next(entry for entry in entries if entry["file"] == "startup.js")
    assert "afterLogo" in startup["symbols"]
    assert feature_map(tmp_path / "missing") == []
    assert calls == []


def test_feature_map_first_comment(monkeypatch, tmp_path):
    monkeypatch.delenv("BR_MAP_MIN", raising=False)
    calls = _stub_code_search(monkeypatch, [])
    (tmp_path / "daily.js").write_text(
        "// Daily reward timer\n// Another comment\nfunction claimReward() {}\n",
        encoding="utf-8",
    )
    assert feature_map(tmp_path) == [
        {"file": "daily.js", "lines": 3, "about": "Daily reward timer", "symbols": ["claimReward"]}
    ]
    assert calls == []


def test_find_origin_without_map_threshold(monkeypatch):
    monkeypatch.delenv("BR_MAP_MIN", raising=False)
    calls = _stub_code_search(monkeypatch, [{"file": "startup.js", "line": 4, "hits": [4]}])
    origin = find_origin(Issue(title="Black screen right after the logo"), REPO)
    assert (origin.file, origin.line) == ("startup.js", 4)
    assert len(calls) == 1
    assert set(calls[0]["files"]) == {path.name for path in REPO.iterdir()}


def test_find_origin_with_feature_map(monkeypatch):
    monkeypatch.setenv("BR_MAP_MIN", "0")
    calls = _stub_code_search(monkeypatch, [
        {"files": ["startup.js", "nope.js"]},
        {"file": "startup.js", "line": 4, "hits": [4, 5]},
    ])
    issue = Issue(title="Black screen right after the logo")
    origin = find_origin(issue, REPO)
    assert (origin.file, origin.line) == ("startup.js", 4)
    assert len(calls) == 2
    assert calls[0] == {"title": issue.title, "reports": [], "map": feature_map(REPO)}
    assert calls[1]["files"] == {
        "startup.js": (REPO / "startup.js").read_text(encoding="utf-8-sig").splitlines()
    }


def test_find_origin_retries_with_all_files(monkeypatch):
    monkeypatch.setenv("BR_MAP_MIN", "0")
    calls = _stub_code_search(monkeypatch, [
        {"files": ["shop.js"]},
        {"file": None, "line": None, "hits": []},
        {"file": "startup.js", "line": 4, "hits": [4]},
    ])
    origin = find_origin(Issue(title="Black screen right after the logo"), REPO)
    assert (origin.file, origin.line) == ("startup.js", 4)
    assert len(calls) == 3
    assert list(calls[1]["files"]) == ["shop.js"]
    assert set(calls[2]["files"]) == {path.name for path in REPO.iterdir()}


def test_feature_map_nested_paths_and_languages(tmp_path):
    (tmp_path / "Scripts").mkdir()
    (tmp_path / "node_modules" / "x").mkdir(parents=True)
    (tmp_path / "node_modules" / "x" / "index.js").write_text("function hidden() {}\n", encoding="utf-8")
    (tmp_path / "Scripts" / "Player.cs").write_text(
        "// player health\npublic class Player {\n    public void TakeDamage(int amount) { }\n}\n",
        encoding="utf-8",
    )
    (tmp_path / "main.go").write_text("func (s *Server) Start(port int) error { return nil }\n", encoding="utf-8")
    (tmp_path / "ui.lua").write_text("-- shop window\nfunction M.open(id)\nend\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Title\nThis class that does things\n", encoding="utf-8")

    entries = {entry["file"]: entry for entry in feature_map(tmp_path)}

    assert set(entries) == {"main.go", "README.md", "ui.lua", "Scripts/Player.cs"}
    assert entries["Scripts/Player.cs"]["symbols"] == ["Player", "TakeDamage"]
    assert entries["Scripts/Player.cs"]["about"] == "player health"
    assert entries["main.go"]["symbols"] == ["Start"]
    assert entries["ui.lua"]["symbols"] == ["M.open"]
    assert entries["README.md"] == {"file": "README.md", "lines": 2, "about": "", "symbols": []}


def test_file_links_from_imports_and_shared_names(tmp_path):
    links = file_links(REPO)
    assert "assets.js" in links["startup.js"]
    assert "shop.js" in links["wallet.js"]
    assert "startup.js" not in links["startup.js"]

    (tmp_path / "Scripts").mkdir()
    (tmp_path / "Scripts" / "Wallet.cs").write_text(
        "public class Wallet {\n    public void GrantGems() { }\n}\n", encoding="utf-8"
    )
    (tmp_path / "Shop.cs").write_text(
        "public class Shop {\n    void Buy() { wallet.GrantGems(); }\n}\n", encoding="utf-8"
    )
    assert file_links(tmp_path) == {"Shop.cs": ["Scripts/Wallet.cs"], "Scripts/Wallet.cs": []}
    assert file_links(tmp_path / "missing") == {}
