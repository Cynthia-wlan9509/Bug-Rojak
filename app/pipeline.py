import json

from app import extract, link, notify, triage
from app.connectors import discord
from app.schema import GameState, Report


def import_reports(gs: GameState) -> int:
    """Import reports for the current game."""
    path = extract.DATA / gs.id / "reports.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    local_ids = {report.id for report in gs.reports}
    messages = {report.msg for report in gs.reports if report.msg}
    additions = []
    for row in rows:
        if row["id"] not in local_ids:
            report = Report.model_validate({**row, "text": row.get("text") or extract.SCREENSHOT_ONLY})
            additions.append(report)
            local_ids.add(report.id)
    for report in discord.fetch_new(gs.chan):
        if report.msg and report.msg in messages:
            continue
        if report.msg:
            messages.add(report.msg)
        additions.append(report.model_copy(update={"text": report.text or extract.SCREENSHOT_ONLY}))

    gs.reports.extend(additions)
    gs.imported = True
    return len(additions)


def _reply_templates(gs, reports):
    langs = dict.fromkeys(report.lang for report in reports)
    templates = {}
    for lang in langs:
        if not lang or lang in {"TH", "MS", "ZH", "EN"} or lang in gs.replies:
            continue
        try:
            templates[lang] = notify.reply_templates(lang)
        except Exception:
            continue
    return templates


def run_all(gs: GameState, progress) -> None:
    """Read, group, and grade reports."""
    try:
        pending = [report for report in gs.reports if not gs.ran or not report.issue]
        if not pending and gs.ran:
            return

        # Publish changes only once grouping and grading both succeed.
        reports = [report.model_copy() for report in pending]
        progress(1)
        extract.read_reports(reports)
        updated_reports = {id(old): new for old, new in zip(pending, reports)}
        templates = _reply_templates(gs, (updated_reports.get(id(report), report) for report in gs.reports))

        progress(2)
        if gs.ran:
            staged = [issue.model_copy(update={"reports": list(issue.reports)}) for issue in gs.issues]
            new_issues = link.attach(reports, staged)
        else:
            staged = []
            new_issues = link.group(reports)

        progress(3)
        changed = [
            (original, draft) for original, draft in zip(gs.issues, staged)
            if len(original.reports) != len(draft.reports)
        ]
        for _, draft in changed:
            triage.recount(draft, gs.stage)
        if new_issues:
            triage.grade(new_issues, gs.stage)
        if not gs.ran:
            new_issues.sort(key=lambda issue: (-issue.score, issue.reports[0].id))

        prefix = "F-" if gs.id == "forest" else "I-"
        numbers = (
            int(issue.id[len(prefix):]) for issue in staged
            if issue.id.startswith(prefix) and issue.id[len(prefix):].isdigit()
        )
        first = max(numbers, default=0) + 1
        for index, issue in enumerate(new_issues, start=first):
            issue.id = f"{prefix}{index}"
            for report in issue.reports:
                report.issue = issue.id

        original_reports = {id(new): old for old, new in zip(pending, reports)}
        for old, new in zip(pending, reports):
            for field in ("lang", "en", "issue", "conf", "why"):
                setattr(old, field, getattr(new, field))
        for issue in [*new_issues, *(draft for _, draft in changed)]:
            issue.reports = [original_reports.get(id(report), report) for report in issue.reports]
        for original, draft in changed:
            for field in ("reports", "conf", "confWhy", "factors", "score", "pri"):
                setattr(original, field, getattr(draft, field))

        if gs.ran:
            gs.issues.extend(new_issues)
        else:
            gs.issues = new_issues
        gs.replies.update(templates)
        gs.ran = True
    finally:
        progress(0)
