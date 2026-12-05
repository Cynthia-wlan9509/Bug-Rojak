import json
import math

from app import llm
from app.schema import Issue


_GRADE_PROMPT = """Grade each issue below. Reply with JSON only, shaped exactly like this example:
{"issues": [{"n": 0, "impact": 45, "what": "Game cannot start", "money": false}]}
n is the issue's position in the list, starting at 0.
impact is one of 45, 25, 15, 5:
45 = players cannot get into the game, or cannot play a match (a black screen when entering a battle or a match counts as 45);
25 = one feature cannot be used;
15 = it works but is delayed or gives a wrong result;
5 = it only looks wrong.
what = an English phrase of at most six words saying what players see.
money = true only if players lost money, ask for a refund, or card or password safety is at risk.
Issues:
"""

_DEFAULT_WHAT = "Works, but not as expected"
_IMPACTS = (5, 15, 25, 45)
_LOWER_IMPACT = {45: 25, 25: 15, 15: 5, 5: 5}


def _number(value, default):
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return default
    return result if math.isfinite(result) else default


def _audience(issue, stage):
    count = len(issue.reports)
    person = "tester" if stage == "Beta" else "player"
    reach = 15 if count >= 4 else 10 if count >= 2 else 5 if count else 0
    description = f"{count} {person}{'s' if count != 1 else ''}" if count else f"No {person} yet"
    factors = [("Reach", description, f"+{reach}")]
    if count:
        languages = len({report.lang for report in issue.reports if report.lang})
        spread = min(10, max(0, languages - 1) * 5)
        factors.append(("Spread", f"{languages} language{'s' if languages != 1 else ''}", f"+{spread}"))
    return factors


def _score(issue):
    issue.score = min(100, sum(int(points) for _, _, points in issue.factors))
    money = any(name == "Money" and int(points) > 0 for name, _, points in issue.factors)
    issue.pri = "P0" if money or issue.score >= 80 else (
        "P1" if issue.score >= 50 else "P2" if issue.score >= 25 else "P3"
    )


def _judge(issues):
    if llm.is_mock():
        return [llm.mock_topic(issue.title) or {} for issue in issues]
    if not issues:
        return []

    request = [
        {"title": issue.title, "reports": [report.en for report in issue.reports]}
        for issue in issues
    ]
    answer = llm.ask_json(_GRADE_PROMPT + json.dumps(request, ensure_ascii=False))
    if not isinstance(answer, dict) or "issues" not in answer:
        raise ValueError("Expected an issues array in the grading response.")
    rows = answer["issues"]
    if isinstance(rows, (str, dict)):
        rows = [rows]
    if not isinstance(rows, list):
        raise ValueError("Expected an issues array in the grading response.")
    by_position = {}
    for index, row in enumerate(rows):
        if isinstance(row, dict):
            position = int(_number(row.get("n"), index))
            if 0 <= position < len(issues):
                by_position.setdefault(position, row)
    return [by_position.get(index, {}) for index in range(len(issues))]


def grade(issues: list[Issue], stage: str, origin: Issue | None = None) -> None:
    """Grade and route issues."""
    ordinary = [issue for issue in issues if not issue.found or issue.reports]
    verdicts = iter(_judge(ordinary))
    for issue in issues:
        if issue.found and not issue.reports:
            prior = next(
                (int(points) for name, _, points in origin.factors if name == "Impact"),
                15,
            ) if origin else 15
            impact, what, money = _LOWER_IMPACT.get(prior, 5), "Same mistake, not hit yet", False
        else:
            row = next(verdicts)
            reported_impact = _number(row.get("impact"), 15)
            impact = min(_IMPACTS, key=lambda value: abs(value - reported_impact))
            what = row.get("what")
            what = " ".join(what.split()[:6]) if isinstance(what, str) else ""
            value = row.get("money")
            money = value is True or value == 1 or (
                isinstance(value, str) and value.strip().lower() in {"true", "1"}
            )

        impact_factor = ("Impact", what or _DEFAULT_WHAT, f"+{impact}")
        money_factor = ("Money", "Players lost money", "+60") if money else ("Money", "No money lost", "+0")
        issue.factors = [money_factor, impact_factor] if money else [impact_factor, money_factor]
        issue.factors.extend(_audience(issue, stage))
        if issue.found:
            issue.factors.append(("Look-ahead", f"Same mistake as {issue.found}", "+10"))
        _score(issue)
        issue.route = "person" if money else "codex"
        issue.routeWhy = (
            "Money was taken. A person fixes it and decides on refunds." if money
            else "A code bug with no money involved. The fix can be read as a diff."
        )


def recount(issue: Issue, stage: str) -> None:
    """Recalculate the issue score."""
    factors = [factor for factor in issue.factors if factor[0] not in {"Reach", "Spread"}]
    position = next((i for i, factor in enumerate(factors) if factor[0] == "Look-ahead"), len(factors))
    factors[position:position] = _audience(issue, stage)
    issue.factors = factors
    _score(issue)
