from app.notify import handoff_note
from app.schema import Code, CodeSpot, Issue, Report


def test_handoff_note(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    reports = [Report(id=str(index), lang=lang, text="Player report", chan="#bugs")
               for index, lang in enumerate(("JA", "EN", "JA"))]
    issue = Issue(id="I-1", pri="P0", title="Lost gems", route="person", reports=reports,
                  code=Code(origin=CodeSpot(file="shop.js", line=12, lines=[])))
    assert handoff_note(issue).splitlines() == [
        "Issue I-1 · P0 · Lost gems",
        "Reports: 3 (JA, EN) · Discord",
        "Likely place: shop.js:12",
        "Money is involved: fix delivery, then decide refunds.",
        'The "fixed" reply to players waits until you mark this fixed.',
    ]
    issue.route = "codex"
    issue.code.origin = None
    lines = handoff_note(issue).splitlines()
    assert len(lines) == 4
    assert lines[2] == "Code: no repository connected, not searched"
