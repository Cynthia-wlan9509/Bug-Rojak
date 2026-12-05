from app import link, llm
from app.schema import Issue, Report


def _stub_agent(monkeypatch, tmp_path, answer):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    monkeypatch.setattr(llm, "is_mock", lambda: False)
    monkeypatch.setattr(llm, "ask_json", answer)


def _report(id, text):
    return Report(id=id, chan="#sky-island-bugs", text=text, en=text, lang="EN")


def test_group_prompt_and_normalizes_model_answer(monkeypatch, tmp_path):
    def answer(prompt):
        assert "Give 60 to 84" in prompt
        return {"issues": [{
            "title": "Black screen after logo.",
            "confWhy": "Same screen after the logo.",
            "reports": [
                {"id": "R06", "conf": 0.95, "why": "Black after the logo.", "extra": "ignore"},
                {"id": "R07", "conf": "0.94"},
            ],
        }]}

    _stub_agent(monkeypatch, tmp_path, answer)
    reports = [_report("R06", "Black after logo."), _report("R07", "Logo then black.")]
    issue, = link.group(reports)
    assert issue.title == "Black screen after logo"
    assert issue.confWhy == ["Same screen after the logo."]
    assert issue.conf == 95
    assert [report.conf for report in issue.reports] == [95, 94]
    assert issue.reports[1].why == "Grouped with reports of the same problem."
    assert issue.code.model_dump(exclude_none=True) == {"variants": []}


def test_attach_threshold_and_single_report_reason(monkeypatch, tmp_path):
    calls = []

    def answer(prompt):
        calls.append(prompt)
        if "Existing issues:" in prompt:
            assert "New reports:" in prompt
            return {"reports": [
                {"id": "D1001", "issue": "I-1", "conf": "0.85", "why": "Same logo symptom."},
                {"id": "D1002", "issue": "I-1", "conf": 59},
                {"id": "D1003", "issue": "I-99", "conf": 98},
            ]}
        return {"issues": [
            {"reports": "D1002"},
            {"reports": "D1003"},
        ]}

    _stub_agent(monkeypatch, tmp_path, answer)
    original = _report("R06", "Black after logo.")
    original.conf = 100
    issue = Issue(id="I-1", title="Black after logo", reports=[original], state=4, route="person")
    incoming = [
        _report("D1001", "Black after the logo again."),
        _report("D1002", "Flickering settings."),
        _report("D1003", "Broken map."),
    ]
    new_issues = link.attach(incoming, [issue])
    assert len(calls) == 2
    assert issue.reports == [original, incoming[0]]
    assert (issue.conf, issue.confWhy) == (93, ["Same logo symptom."])
    assert (issue.state, issue.route) == (4, "person")
    assert incoming[0].issue == "I-1"
    assert [new.reports[0].id for new in new_issues] == ["D1002", "D1003"]
