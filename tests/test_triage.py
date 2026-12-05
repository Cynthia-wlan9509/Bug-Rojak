from app import llm, triage
from app.schema import Issue, Report


def _environment(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))


def test_grade_prompt_mentions_match_and_formats_factors(monkeypatch, tmp_path):
    _environment(monkeypatch, tmp_path)
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    calls = []

    def answer(prompt):
        calls.append(prompt)
        assert "cannot play a match" in prompt
        return {"issues": {"n": "0", "impact": "45.0", "what": "Black screen when entering a battle again"}}

    monkeypatch.setattr(llm, "ask_json", answer)
    issue = Issue(title="Battle freezes", reports=[
        Report(id="R11", chan="#sky-island-bugs", text="Battle freezes", en="Battle freezes", lang="EN"),
    ])
    triage.grade([issue], "Live")
    assert len(calls) == 1
    assert issue.factors[0] == ("Impact", "Black screen when entering a battle", "+45")
    assert all(points.startswith("+") for _, _, points in issue.factors)
    assert (issue.score, issue.pri, issue.route) == (50, "P1", "codex")


def test_look_ahead_recount_keeps_impact_and_route(monkeypatch, tmp_path):
    _environment(monkeypatch, tmp_path)
    origin = Issue(id="I-2", title="Black screen after logo")
    triage.grade([origin], "Beta")
    issue = Issue(title="Another black screen", found=origin.id, state=3)
    triage.grade([issue], "Beta", origin=origin)
    impact = ("Impact", "Same mistake, not hit yet", "+25")
    assert issue.factors == [
        impact, ("Money", "No money lost", "+0"), ("Reach", "No tester yet", "+0"),
        ("Look-ahead", "Same mistake as I-2", "+10"),
    ]
    previous_route = issue.route, issue.routeWhy
    issue.reports.append(Report(id="D1001", chan="#bugs", text="Black", lang="EN"))
    triage.recount(issue, "Beta")
    assert issue.factors == [
        impact, ("Money", "No money lost", "+0"), ("Reach", "1 tester", "+5"),
        ("Spread", "1 language", "+0"), ("Look-ahead", "Same mistake as I-2", "+10"),
    ]
    assert (issue.score, issue.pri) == (40, "P2")
    assert (issue.route, issue.routeWhy) == previous_route
