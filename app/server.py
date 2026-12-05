import math
import os
import shutil
import stat
from contextlib import asynccontextmanager
from pathlib import Path
from threading import RLock, Thread
from time import monotonic

from fastapi import Body, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app import llm, notify, pipeline, store
from app.schema import State


ROOT = Path(__file__).resolve().parents[1]
lock = RLock()
state: State
ETA = {
    "import": (3, 3), "run": (90, 25), "sort": (45, 15),
    "find-code": (20, 8), "look-ahead": (20, 8), "fix": (60, 60),
    "send": (2, 2), "agent": (1, 5),
}
REPLIES = {
    "S1": {
        "TH": "ได้รับรายงานของคุณแล้วค่ะ ทีมงานกำลังตรวจสอบ",
        "MS": "Kami telah menerima laporan anda. Pasukan kami sedang menyemak.",
        "ZH": "已收到你的反馈，我们正在排查。",
        "EN": "We got your report. The team is looking into it.",
    },
    "S2": {
        "TH": "เราพบสาเหตุของปัญหาแล้วค่ะ กำลังแก้ไขอยู่",
        "MS": "Kami telah menemui punca masalah ini dan sedang membaikinya.",
        "ZH": "已经找到原因，正在修复。",
        "EN": "We found the cause. A fix is on the way.",
    },
    "S3": {
        "TH": "ขอบคุณที่แจ้งปัญหานะคะ เราแก้ไขแล้วในเวอร์ชัน 1.4.2",
        "MS": "Terima kasih kerana melaporkan. Masalah ini telah dibaiki dalam versi 1.4.2.",
        "ZH": "谢谢你的反馈，这个问题已在 1.4.2 版本修复。",
        "EN": "Thanks for the report. This is fixed in version 1.4.2.",
    },
}
PRIVATE_REPORT_FIELDS = {"mock_en", "msg", "our_msg"}


@asynccontextmanager
async def lifespan(app):
    global state
    state = store.load()
    llm.set_agent(state.agent, state.api_key, state.api_model)
    for game in state.games.values():
        game.running = 0
    yield


app = FastAPI(lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    return JSONResponse({"detail": "Invalid request body."}, status_code=400)


def view(state: State) -> dict:
    """Build the complete API state from the saved state."""
    game = state.games[state.cur]
    games = []
    for item in state.games.values():
        row = item.model_dump(include={
            "id", "name", "stage", "chan", "repo", "discord", "code", "imported", "ran",
        })
        row.update(files=sum(path.is_file() for path in (ROOT / item.repo).rglob("*")),
                   reports=len(item.reports), issues=len(item.issues))
        games.append(row)
    issues = []
    membership = {}
    for issue in sorted(game.issues, key=lambda issue: -issue.score):
        row = issue.model_dump(exclude_none=True, exclude={
            "reports": {"__all__": PRIVATE_REPORT_FIELDS},
            "code": {"variants": {"__all__": {"title"}}},
        })
        for report in row["reports"]:
            report["issue"] = issue.id
            membership[report["id"]] = {
                key: report[key] for key in ("issue", "conf", "why") if key in report
            }
        issues.append(row)
    reports = []
    for report in game.reports:
        row = report.model_dump(exclude_none=True, exclude=PRIVATE_REPORT_FIELDS)
        row.update(membership.get(report.id, {}))
        reports.append(row)
    mock = not state.agent or os.getenv("BR_MOCK") == "1"
    result = {
        "cur": state.cur, "agent": state.agent,
        "api": {"key": bool(state.api_key), "model": state.api_model or ""},
        "running": game.running,
        "eta": {key: state.took.get(key, 1 if mock else defaults[state.agent == "api"])
                for key, defaults in ETA.items()},
        "games": games, "reports": reports, "issues": issues,
        "replies": {
            stage: {**texts, **{lang: translations[stage]
                                for lang, translations in game.replies.items()
                                if lang not in texts and stage in translations}}
            for stage, texts in REPLIES.items()
        },
        "accuracy": state.accuracy,
    }
    if game.error:
        result["error"] = game.error
    return result


def bad(detail):
    raise HTTPException(400, detail)


def idle():
    if any(game.running or any(issue.working is not None for issue in game.issues)
           for game in state.games.values()):
        bad("Wait for the current work to finish.")


def save_view():
    store.save(state)
    return view(state)


def record(key, started):
    if not llm.is_mock():
        state.took[key] = max(1, math.ceil(monotonic() - started))


@app.get("/api/state")
def get_state():
    with lock:
        return view(state)


@app.post("/api/agent")
def choose_agent(body: dict = Body(default={})):
    with lock:
        idle()
        started = monotonic()
        agent = body.get("agent")
        mock = os.getenv("BR_MOCK") == "1"
        if agent == "desktop":
            if not mock and not shutil.which(os.getenv("CODEX_BIN", "codex")):
                bad("Codex was not found on this computer. Install the Codex CLI or set CODEX_BIN.")
            llm.set_agent("desktop")
            profile = "desktop:"
        elif agent == "api":
            if any(not isinstance(body.get(field, ""), str) for field in ("key", "model")):
                bad("API key and model must be strings.")
            key = body.get("key") or state.api_key or os.getenv("OPENAI_API_KEY")
            model = body.get("model") or state.api_model or os.getenv("BR_API_MODEL")
            if not key:
                bad("Enter an API key first.")
            if not model:
                bad("Enter a model name first.")
            llm.set_agent("api", key, model)
            if not mock:
                try:
                    llm.check()
                except Exception as exc:
                    llm.set_agent(state.agent, state.api_key, state.api_model)
                    bad(f"Could not reach the API : {exc}")
            state.api_key, state.api_model = key, model
            profile = f"api:{model}"
        else:
            bad("Choose desktop or api.")
        if state.took_for != profile:
            state.took.clear()
            state.took_for = profile
        state.agent = agent
        record("agent", started)
        return save_view()


def require_game(game_id):
    if game_id not in state.games:
        raise HTTPException(404, "Game not found.")
    return state.games[game_id]


@app.post("/api/games/{game_id}/open")
def open_game(game_id: str):
    with lock:
        game = require_game(game_id)
        idle()
        state.cur = game.id
        return save_view()


@app.post("/api/games/{game_id}/channel")
def connect_channel(game_id: str):
    with lock:
        require_game(game_id).discord = True
        return save_view()


@app.post("/api/games/{game_id}/repo")
def connect_repository(game_id: str):
    with lock:
        require_game(game_id).code = True
        return save_view()


def start_run(game):
    started = monotonic()
    key = "sort" if game.ran else "run"
    game.running, game.error = 1, None
    result = save_view()

    def progress(value):
        if value:
            with lock:
                game.running = value
                store.save(state)

    def work():
        error = None
        try:
            pipeline.run_all(game, progress)
        except Exception as exc:
            error = f"Could not sort reports : {exc}"
        finally:
            with lock:
                game.running, game.error = 0, error
                if not error:
                    record(key, started)
                store.save(state)

    Thread(target=work, daemon=True).start()
    return result


@app.post("/api/games/{game_id}/import")
def import_reports(game_id: str):
    with lock:
        game = require_game(game_id)
        idle()
        if not game.discord:
            bad("Connect a channel first.")
        started = monotonic()
        snapshot = game.model_copy(deep=True)
        try:
            count = pipeline.import_reports(game)
        except Exception as exc:
            state.games[game_id] = snapshot
            bad(f"Could not import reports : {exc}")
        record("import", started)
        if game.ran and count:
            return start_run(game)
        return save_view()


@app.post("/api/games/{game_id}/run")
def run_reports(game_id: str):
    with lock:
        game = require_game(game_id)
        idle()
        if not game.imported:
            bad("There are no reports yet. Import first.")
        if not state.agent:
            bad("Choose an agent first.")
        if game.ran and all(report.issue for report in game.reports):
            bad("Nothing new to sort.")
        return start_run(game)


def remove_readonly(func, path, exc):
    if not isinstance(exc, PermissionError):
        raise exc
    os.chmod(path, stat.S_IWRITE)
    func(path)


@app.post("/api/reset")
def reset():
    with lock:
        idle()
        work = Path(os.getenv("BR_STATE", "state")) / "work"
        if work.exists():
            shutil.rmtree(work, onexc=remove_readonly)
        fresh = store.reset()
        for field in State.model_fields:
            setattr(state, field, getattr(fresh, field))
        llm.set_agent(None)
        return view(state)


def require_issue(issue_id):
    game = state.games[state.cur]
    for issue in game.issues:
        if issue.id == issue_id:
            return game, issue
    raise HTTPException(404, "Issue not found.")


@app.post("/api/issues/{issue_id}/merge")
def merge(issue_id: str):
    with lock:
        _, issue = require_issue(issue_id)
        if issue.state != 0:
            bad("This issue is not waiting for a merge.")
        issue.state = 1
        return save_view()


@app.post("/api/issues/{issue_id}/handoff")
def handoff(issue_id: str):
    with lock:
        game, issue = require_issue(issue_id)
        if not ((issue.state == 1 and not game.code)
                or (issue.state == 2 and issue.route == "person")):
            bad("This issue is not ready for hand-off.")
        try:
            issue.handoff = notify.handoff_note(issue)
        except Exception as exc:
            bad(f"Could not write the hand-off note : {exc}")
        if issue.route == "codex":
            issue.manual = True
        issue.state = 4
        return save_view()


app.mount("/", StaticFiles(directory=ROOT / "app/static", html=True))
