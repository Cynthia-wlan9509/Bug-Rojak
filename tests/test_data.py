import json
from pathlib import Path

import pytest
from PIL import Image


DATA = Path(__file__).resolve().parents[1] / "data"
CASES = [
    (
        "sky",
        16,
        [
            ("R01", "จ่ายเงินซื้อเพชรแล้ว แต่เพชรไม่เข้าเลยค่ะ"),
            ("R02", "充了 648，扣款成功，钻石没到账。"),
            ("R03", "Dah bayar tapi permata tak masuk."),
            ("R04", "Charged twice for the gem pack and got nothing."),
            ("R05", ""),
            ("R06", "พอโลโก้หายไป หน้าจอก็ดำค้าง เข้าเกมไม่ได้เลย"),
            ("R07", "Lepas logo hilang, skrin hitam sahaja. Dah cuba buka semula."),
            ("R08", "更新后打开游戏，过了 Logo 就一直黑屏。"),
            ("R09", "The logo fades out and I just get a black screen."),
            ("R10", ""),
            ("R11", "匹配成功后进战斗就黑屏，只能强退。"),
            ("R12", "Ganjaran harian reset balik bila buka semula game."),
            ("R13", "Daily reward countdown starts over every time I relaunch."),
            ("R14", "Timer hadiah harian jadi 24 jam semula."),
            ("R15", "ตัวหนังสือในหน้าตั้งค่าโดนตัด อ่านไม่ครบ"),
            ("R16", "เมนูตั้งค่าภาษาไทยตัวอักษรล้นกรอบ"),
        ],
        [
            ("Paid for gems but nothing arrived", ["R01","R02","R03","R04","R05"]),
            ("Game stays on a black screen after the logo", ["R06","R07","R08","R09","R10"]),
            ("Battle screen goes black when a match starts", ["R11"]),
            ("Daily reward timer resets after reopening the game", ["R12","R13","R14"]),
            ("Settings label is cut off in Thai", ["R15","R16"]),
            ("Guild hall may go black on entry", []),
        ],
        ["R01","R05","R06","R10","R14","R15"],
    ),
    (
        "forest",
        4,
        [
            ("F01", "My car drops straight through the wooden bridge on Canyon."),
            ("F02", "Kereta jatuh tembus jambatan dalam trek Canyon."),
            ("F03", "峡谷赛道那座木桥，车开上去直接掉下去了。"),
            ("F04", "ตัวจับเวลารอบทับกับแผนที่เล็ก มองไม่เห็นทาง"),
        ],
        [
            ("Car falls through the bridge on the Canyon track", ["F01","F02","F03"]),
            ("Lap timer overlaps the minimap", ["F04"]),
        ],
        ["F01","F04"],
    ),
]


@pytest.mark.parametrize("game, count, originals, groups, shot_ids", CASES)
def test_demo_data(game, count, originals, groups, shot_ids, monkeypatch, tmp_path):
    for name in (
        "DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY",
        "BR_API_MODEL",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))

    folder = DATA / game
    reports = json.loads((folder / "reports.json").read_text(encoding="utf-8"))
    answers = json.loads((folder / "answers.json").read_text(encoding="utf-8"))

    assert len(reports) == count
    assert [(report["id"], report["text"]) for report in reports] == originals
    assert [(issue["title"], issue["reports"]) for issue in answers["issues"]] == groups

    filenames = [f"{report_id}.png" for report_id in shot_ids]
    assert [report["shot"] for report in reports if "shot" in report] == filenames
    assert {path.name for path in (folder / "shots").iterdir()} == set(filenames)
    for filename in filenames:
        with Image.open(folder / "shots" / filename) as shot:
            assert shot.format == "PNG"
            assert shot.size == (720, 405)
            shot.verify()
