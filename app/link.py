import json
import math

from app import llm
from app.schema import Issue, Report


_GROUP_PROMPT = """Group these player bug reports: reports describing the same problem go into one issue. Reply with JSON only, shaped exactly like this example:
{"issues": [{"title": "Black screen after logo", "confWhy": ["All of them describe a black screen right after the logo."], "reports": [{"id": "R06", "conf": 95, "why": "Black screen after the logo."}]}]}
Every report id appears exactly once.
title = a short English name of the problem, no period.
confWhy = at most three short English sentences on why these reports belong together.
conf = an integer from 0 to 100: how sure you are that this report belongs to this issue.
Give 85 or more when the report states the same symptom and the same condition as the others.
Give 60 to 84 when you are not sure: the report leaves out the key condition the others state (for example the others say "after relaunching" and this one does not), or its symptom has another explanation (for example a time zone difference).
why = one short English sentence.
Reports:
"""

_ATTACH_PROMPT = """New player bug reports came in. For each one, decide whether it describes the same problem as one of the existing issues. Reply with JSON only, shaped exactly like this example:
{"reports": [{"id": "D1234", "issue": "I-2", "conf": 90, "why": "Black screen right after the logo."}, {"id": "D5678", "issue": null, "conf": 0, "why": "No existing issue is about guild chat."}]}
Every new report id appears exactly once.
issue = the id of the existing issue that is the same problem, or null when none fits.
conf = an integer from 0 to 100: how sure you are that this report belongs to that issue. Give 85 or more when it states the same symptom and the same condition as that issue. Give 60 to 84 when you are not sure. When you would go below 60, use null for issue instead.
why = one short English sentence.
Existing issues:
"""

_ONLY_REPORT = "The only report of this problem."


def _report_rows(reports):
    return [{"id": report.id, "en": report.en} for report in reports]


def _array(value):
    if isinstance(value, (str, dict)):
        return [value]
    return value if isinstance(value, list) else []


def _text(value, default=""):
    return value.strip() if isinstance(value, str) and value.strip() else default


def _confidence(value, default=0):
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return default
    if not math.isfinite(number):
        return default
    return int(min(100, max(0, number * 100 if number <= 1 else number)) + 0.5)


def _average(reports):
    return int(sum(report.conf or 0 for report in reports) / len(reports) + 0.5)


def _title(report):
    return (report.en or report.text).strip().rstrip(".") or "Player report"


def _mock_match(report, topic):
    words = [word for word in topic["words"] if word in report.en.lower()]
    return (95 if len(words) >= 2 else 70), f"Mentions {', '.join(words)}."


def _issue(title, reasons, reports):
    if len(reports) == 1:
        reports[0].conf, reports[0].why = 100, _ONLY_REPORT
        reasons = []
    return Issue(title=title, conf=_average(reports), confWhy=reasons, reports=reports)


def _mock_group(reports):
    buckets = {}
    for index, report in enumerate(reports):
        topic = llm.mock_topic(report.en)
        key = topic["topic"] if topic else index
        buckets.setdefault(key, []).append(report)
        if topic:
            report.conf, report.why = _mock_match(report, topic)
    return [
        _issue(_title(members[0]), [f"{len(members)} reports mention the same thing: {key}"], members)
        for key, members in buckets.items()
    ]


def group(reports: list[Report]) -> list[Issue]:
    """Group reports into issues."""
    if not reports:
        return []
    if llm.is_mock():
        return _mock_group(reports)

    answer = llm.ask_json(_GROUP_PROMPT + json.dumps(_report_rows(reports), ensure_ascii=False))
    if not isinstance(answer, dict) or "issues" not in answer:
        raise ValueError("Expected an issues array in the grouping response.")
    by_id = {report.id: report for report in reports}
    by_order = {report.id: index for index, report in enumerate(reports)}
    used = set()
    issues = []
    for row in _array(answer["issues"]):
        if not isinstance(row, dict):
            continue
        members = []
        for entry in _array(row.get("reports")):
            if isinstance(entry, str):
                entry = {"id": entry}
            if not isinstance(entry, dict):
                continue
            key = _text(entry.get("id"))
            if key not in by_id or key in used:
                continue
            used.add(key)
            report = by_id[key]
            report.conf = _confidence(entry.get("conf"), 70)
            report.why = _text(entry.get("why"), "Grouped with reports of the same problem.")
            members.append(report)
        if members:
            members.sort(key=lambda report: by_order[report.id])
            reasons = [reason for value in _array(row.get("confWhy")) if (reason := _text(value))]
            title = _text(row.get("title"), _title(members[0])).rstrip(".")
            issues.append(_issue(title or _title(members[0]), reasons[:3], members))
    issues.extend(_issue(_title(report), [], [report]) for report in reports if report.id not in used)
    return sorted(issues, key=lambda issue: by_order[issue.reports[0].id])


def attach(reports: list[Report], issues: list[Issue]) -> list[Issue]:
    """Attach reports and return any new issues."""
    if not reports:
        return []
    if not issues:
        return group(reports)

    by_id = {issue.id: issue for issue in issues}
    matches = {}
    if llm.is_mock():
        by_topic = {}
        for issue in issues:
            topic = llm.mock_topic(issue.title)
            if topic:
                by_topic.setdefault(topic["topic"], issue.id)
        for report in reports:
            topic = llm.mock_topic(report.en)
            if topic and topic["topic"] in by_topic:
                matches[report.id] = (by_topic[topic["topic"]], *_mock_match(report, topic))
    else:
        existing = [
            {"id": issue.id, "title": issue.title, "reports": [{"en": report.en} for report in issue.reports]}
            for issue in issues
        ]
        prompt = (
            _ATTACH_PROMPT + json.dumps(existing, ensure_ascii=False)
            + "\nNew reports:\n" + json.dumps(_report_rows(reports), ensure_ascii=False)
        )
        answer = llm.ask_json(prompt)
        if not isinstance(answer, dict) or "reports" not in answer:
            raise ValueError("Expected a reports array in the attachment response.")
        for row in _array(answer["reports"]):
            if isinstance(row, dict):
                matches.setdefault(_text(row.get("id")), (
                    _text(row.get("issue")), _confidence(row.get("conf")),
                    _text(row.get("why"), "Describes the same problem."),
                ))

    unmatched = []
    additions = []
    for report in reports:
        issue_id, conf, why = matches.get(report.id, ("", 0, ""))
        if issue_id in by_id and conf >= 60:
            additions.append((report, by_id[issue_id], conf, why))
        else:
            unmatched.append(report)

    new_issues = group(unmatched) if unmatched else []
    for report, issue, conf, why in additions:
        report.issue, report.conf, report.why = issue.id, conf, why
        if len(issue.reports) == 1:
            issue.confWhy = [why]
        issue.reports.append(report)
        issue.conf = _average(issue.reports)
    return new_issues
