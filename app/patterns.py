import re
from pathlib import Path

from app.codesearch import _source_files
from app.schema import Issue, LearnedPattern, State


BUILTIN_PATTERNS = (
    LearnedPattern(
        id="scene-before-load",
        name="Scene shown before assets load",
        description="Calling showScene() before assets.load() causes black screens on slower devices.",
        regex=r"showScene\([^)]+\)\s*;?\s*\n\s*(?:await\s+)?assets\.load\(",
        fix_hint="Await assets.load(scene) before calling showScene(scene).",
        builtin=True,
    ),
    LearnedPattern(
        id="missing-bridge-collider",
        name="Track bridge missing physics collider",
        description="addBridge() call defines a mesh without a collider property.",
        regex=r"addBridge\([^)]*mesh\s*:[^)]*\)",
        fix_hint="Include collider configuration in addBridge() definitions.",
        builtin=True,
    ),
    LearnedPattern(
        id="css-overflow-clip",
        name="Fixed height with overflow: hidden clips tall scripts",
        description="Fixed pixel height paired with overflow: hidden truncates Thai and multi-line labels.",
        regex=r"height\s*:\s*\d+px\s*;[\s\S]{0,80}overflow\s*:\s*hidden",
        fix_hint="Use min-height and overflow: visible for internationalized labels.",
        builtin=True,
    ),
    LearnedPattern(
        id="timer-reset-on-launch",
        name="Daily timer restarted unconditionally on launch",
        description="Calling timer.start(DAY) on launch resets countdowns instead of resuming saved state.",
        regex=r"timer\.start\(\s*DAY\s*\)",
        fix_hint="Resume persisted timer timestamp before starting a fresh countdown.",
        builtin=True,
    ),
)


def ensure_defaults(state: State) -> list[LearnedPattern]:
    existing = {p.id for p in state.patterns}
    for item in BUILTIN_PATTERNS:
        if item.id not in existing:
            state.patterns.append(item.model_copy(deep=True))
    return state.patterns


def learn_from_issue(state: State, issue: Issue) -> LearnedPattern | None:
    """Extract and store a reusable bug pattern when a human approves a fix at Gate 2."""
    ensure_defaults(state)
    if not issue.fix or not issue.fix.diff:
        return None
    deleted = [line.t.strip() for line in issue.fix.diff if line.k == "del" and line.t.strip()]
    added = [line.t.strip() for line in issue.fix.diff if line.k == "add" and line.t.strip()]
    if not deleted:
        return None
    sample = deleted[0]
    pattern_id = f"learned-{issue.id.lower()}"
    if any(p.id == pattern_id for p in state.patterns):
        return None
    escaped = re.escape(sample[:80])
    hint = issue.fix.summary or (f"Replace `{sample[:48]}` with `{added[0][:48]}`" if added else "Review similar call site.")
    learned = LearnedPattern(
        id=pattern_id,
        name=f"Learned from {issue.id}: {issue.title[:64]}",
        description=f"Extracted automatically after human approval of {issue.fix.branch}.",
        regex=escaped,
        fix_hint=hint,
        source_issue=issue.id,
        builtin=False,
    )
    state.patterns.append(learned)
    state.metrics.patterns_learned += 1
    return learned


def scan_repo(repo_dir, patterns: list[LearnedPattern]) -> list[dict]:
    """Scan a repository against built-in and learned patterns with zero LLM tokens."""
    try:
        files = _source_files(repo_dir)
    except (OSError, TypeError, ValueError):
        return []
    joined = {name: "\n".join(lines) for name, lines in files.items()}
    results = []
    for pat in patterns:
        hits = []
        try:
            compiled = re.compile(pat.regex, re.MULTILINE)
        except re.error:
            compiled = None
        if compiled is not None:
            for fname, text in joined.items():
                for match in compiled.finditer(text):
                    if pat.id == "missing-bridge-collider" and "collider" in match.group(0):
                        continue
                    line_no = text.count("\n", 0, match.start()) + 1
                    hits.append({"file": fname, "line": line_no})
        results.append({
            "id": pat.id,
            "name": pat.name,
            "description": pat.description,
            "fix_hint": pat.fix_hint,
            "source_issue": pat.source_issue,
            "builtin": pat.builtin,
            "matches": hits[:12],
            "hit_count": len(hits),
        })
    return results
