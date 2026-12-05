from pathlib import Path

import pytest


DEMO_GAME = Path(__file__).resolve().parents[1] / "demo_game"

EXPECTED = {
    "sky-island/assets.js": ("async load(name) {", "function showScene(name) {"),
    "sky-island/startup.js": (
        'function afterLogo() {\n  showScene("home");\n  assets.load("home");\n}',
    ),
    "sky-island/battle.js": (
        'function startMatch() {\n  showScene("battle");\n  assets.load("battle");\n}',
    ),
    "sky-island/guild.js": (
        'function openGuildHall() {\n  showScene("guild");\n  assets.load("guild");\n}',
    ),
    "sky-island/shop.js": (
        'await assets.load("shop");\n  showScene("shop");',
    ),
    "sky-island/mailbox.js": (
        'await assets.load("mailbox");\n  showScene("mailbox");',
    ),
    "sky-island/wallet.js": (
        'import { grantGems } from "./shop.js";',
        "async function onPaid(order) {\n  try {\n    await grantGems(order);",
        '} catch {\n    // no retry or refund\n    console.error("PAY-302");\n'
        "    return false;\n  }",
    ),
    "sky-island/daily.js": ("function onLaunch() {\n  timer.start(DAY);",),
    "sky-island/settings.css": (".label {\n  height: 20px;\n  overflow: hidden;\n}",),
    "forest-rally/main.js": (
        'import { loadCanyon } from "./canyon_track.js";',
        'import { loadDesert } from "./desert_track.js";',
        "return load(addBridge);",
    ),
    "forest-rally/canyon_track.js": ('addBridge("canyon", { mesh: "wood_bridge" });',),
    "forest-rally/desert_track.js": (
        'addBridge("desert", { mesh: "stone_bridge", collider: "box" });',
    ),
    "forest-rally/hud.css": (
        ".lap-timer {\n  position: absolute;\n  top: 16px;\n  right: 16px;",
        ".minimap {\n  position: absolute;\n  top: 16px;\n  right: 16px;",
    ),
}


@pytest.mark.parametrize("relative_path, snippets", EXPECTED.items())
def test_demo_game_file(relative_path, snippets, monkeypatch):
    for name in (
        "DISCORD_BOT_TOKEN",
        "DISCORD_CHANNELS",
        "BR_MOCK",
        "BR_STATE",
        "CODEX_BIN",
        "OPENAI_API_KEY",
        "BR_API_MODEL",
    ):
        monkeypatch.delenv(name, raising=False)

    path = DEMO_GAME / relative_path
    assert path.is_file(), f"Missing demo file: {relative_path}"
    source = path.read_text(encoding="utf-8")
    assert 15 <= len(source.splitlines()) <= 30
    for snippet in snippets:
        assert snippet in source

    if relative_path in {
        "sky-island/startup.js",
        "sky-island/battle.js",
        "sky-island/guild.js",
    }:
        assert "async " + snippets[0] not in source
