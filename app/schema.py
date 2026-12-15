from pydantic import BaseModel, Field


class Report(BaseModel):
    id: str
    lang: str = ""
    text: str
    en: str = ""
    shot: str | None = None
    chan: str
    issue: str | None = None
    conf: int | None = None
    why: str | None = None
    mock_en: str | None = None
    msg: str | None = None
    our_msg: str | None = None
    author: str = ""
    held: str = ""
    cleared: bool = False


class CodeLine(BaseModel):
    n: int | str
    t: str
    k: str | None = None


class CodeSpot(BaseModel):
    file: str
    line: int
    lines: list[CodeLine]


class Variant(CodeSpot):
    issue: str | None = None
    known: int = 0
    on: bool = False
    title: str | None = None


class Code(BaseModel):
    origin: CodeSpot | None = None
    variants: list[Variant] = Field(default_factory=list)


class Fix(BaseModel):
    summary: str
    branch: str
    diff: list[CodeLine] | None = None


class Followup(BaseModel):
    who: int
    text: str
    en: str
    handled: str | None = None


class Issue(BaseModel):
    id: str = ""
    pri: str = ""
    score: int = 0
    title: str
    route: str = ""
    routeWhy: str = ""
    conf: int = 0
    confWhy: list[str] = Field(default_factory=list)
    rec: bool | None = None
    pattern: str | None = None
    state: int = 0
    ahead: str | None = None
    found: str | None = None
    working: int | None = None
    error: str | None = None
    handoff: str | None = None
    manual: bool | None = None
    fixedBy: str | None = None
    fixed: list[CodeSpot] | None = None
    reports: list[Report] = Field(default_factory=list)
    factors: list[tuple[str, str, str]] = Field(default_factory=list)
    code: Code = Field(default_factory=Code)
    fix: Fix | None = None
    followup: Followup | None = None
    sent: dict[str, bool] = Field(default_factory=dict)
    text: dict[str, str] = Field(default_factory=dict)


class GateMetrics(BaseModel):
    merges_confirmed: int = 0
    merges_split: int = 0
    fixes_approved: int = 0
    fixes_rejected: int = 0
    handoffs: int = 0
    manual_fixed: int = 0
    replies_sent: int = 0
    held_blocked: int = 0
    held_released: int = 0
    pii_redacted: int = 0
    patterns_learned: int = 0


class LearnedPattern(BaseModel):
    id: str
    name: str
    description: str
    regex: str
    fix_hint: str
    source_issue: str = ""
    builtin: bool = False


class GameState(BaseModel):
    id: str
    name: str
    stage: str
    chan: str
    repo: str
    discord: bool = False
    channels: list[str] = Field(default_factory=lambda: ["discord"])
    code: bool = False
    fmap: bool = True
    imported: bool = False
    ran: bool = False
    running: int = 0
    error: str | None = None
    reports: list[Report] = Field(default_factory=list)
    issues: list[Issue] = Field(default_factory=list)
    held: list[Report] = Field(default_factory=list)
    last_seen: str | None = None
    replies: dict[str, dict[str, str]] = Field(default_factory=dict)


class State(BaseModel):
    cur: str = "sky"
    agent: str | None = None
    api_key: str | None = None
    api_model: str | None = None
    api_base: str | None = None
    took: dict[str, float] = Field(default_factory=dict)
    took_for: str = ""
    accuracy: dict[str, int] | None = None
    metrics: GateMetrics = Field(default_factory=GateMetrics)
    patterns: list[LearnedPattern] = Field(default_factory=list)
    games: dict[str, GameState] = Field(default_factory=dict)
