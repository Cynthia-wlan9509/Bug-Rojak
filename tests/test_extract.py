import json
from pathlib import Path

from app import extract, llm
from app.schema import Report


def test_reads_all_six_sky_screenshots(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    rows = json.loads((extract.DATA / "sky" / "reports.json").read_text(encoding="utf-8"))
    reports = [
        Report.model_validate({**row, "text": row.get("text") or extract.SCREENSHOT_ONLY})
        for row in rows
    ]
    calls = []

    def answer(prompt, images):
        calls.append(prompt)
        assert len(images) == 6
        assert all(Path(image).is_file() for image in images)
        assert {Path(image).name for image in images} == {r.shot for r in reports if r.shot}
        submitted = json.loads(prompt.split("Reports:\n", 1)[1])
        assert [row["image"] for row in submitted if "image" in row] == list(range(1, 7))
        return {"reports": [{"id": report.id, "en": "An English description."} for report in reports]}

    monkeypatch.setattr(llm, "ask_json", answer)
    extract.read_reports(reports)
    assert len(reports) == 16
    assert len(calls) == 1
    assert all(report.en == report.text for report in reports if report.lang == "EN")
    assert all(report.en == "An English description." for report in reports if report.lang != "EN")
