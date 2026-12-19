import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "data" / "swlink-demo.json"
JS_PATH = ROOT / "app" / "static" / "swlink.js"
HTML_PATH = ROOT / "app" / "static" / "index.html"
KEYS = ["personas", "supporters", "codes", "players", "queue", "tag_replies", "ledger", "workspaces", "audit"]


def _text(path):
    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf"), f"{path.name} has a BOM"
    return raw.decode("utf-8")


def test_demo_json_has_top_level_keys():
    data = json.loads(_text(JSON_PATH))
    for key in KEYS:
        assert key in data and data[key], key
    assert 2 <= len(data["personas"]) <= 3
    assert 3 <= len(data["queue"]) <= 4
    assert {w["game"] for w in data["workspaces"]} == {"Sky Island", "Forest Rally"}


def test_demo_json_has_nothing_sensitive():
    text = _text(JSON_PATH)
    assert not re.search(r"(?<!\d)\d{17,19}(?!\d)", text)
    assert "sk-" not in text
    assert "@" not in text


def test_swlink_js_is_sane():
    text = _text(JS_PATH)
    assert "window.brSwlink" in text
    assert not re.search(r"\?\?[\"' ]", text)
    assert "localStorage" not in text and "fetch(" not in text
    assert any("\u4e00" <= ch <= "\u9fff" for ch in text)


def test_index_html_wires_swlink():
    text = _text(HTML_PATH)
    css = text.index('<link rel="stylesheet" href="swlink.css">')
    assert css > text.index('href="polish.css"')
    js = text.index('<script src="swlink.js"></script>')
    assert js < text.index('<script src="app.js"></script>')
    assert (ROOT / "app" / "static" / "swlink.css").is_file()
