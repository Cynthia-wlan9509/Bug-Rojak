import math
import os
import re
import shutil
import stat
import subprocess
import unicodedata
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path
from threading import RLock, Thread
from time import monotonic

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import agentfix, codesearch, guard, llm, notify, pipeline, store, triage, variants
from app.connectors import discord
from app.schema import CodeSpot, State


ROOT = Path(__file__).resolve().parents[1]
lock = RLock()
state: State
STARTED_AT = monotonic()
ETA = {
    "import": (3, 3), "run": (90, 25), "sort": (45, 15),
    "find-code": (20, 8), "look-ahead": (20, 8), "fix": (60, 60),
    "send": (2, 2), "agent": (1, 5),
}
PRIVATE_REPORT_FIELDS = {"mock_en", "msg", "our_msg", "author", "held", "cleared"}
followup_checked = {}
fix_started = {}
repo_maps = {}
_rate_lock = RLock()
_rate_hits: dict[tuple[str, str], deque[float]] = {}
GITHUB = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?")
SAFE_SHOT = re.compile(r"[A-Za-z0-9_.-]+\.png")


def _rate_limit(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, ""))
    except ValueError:
        return default
    return max(0, value)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "").strip()
    if forwarded:
        return forwarded.split(",")[0].strip() or "unknown"
    real_ip = request.headers.get("x-real-ip", "").strip()
    if real_ip:
        return real_ip
    return request.client.host if request.client else "unknown"


def _check_rate_limit(ip: str, bucket: str, limit: int, window: float = 60.0) -> int:
    if limit <= 0:
        return 0
    now = monotonic()
    cutoff = now - window
    with _rate_lock:
        hits = _rate_hits.setdefault((ip, bucket), deque())
        while hits and hits[0] <= cutoff:
            hits.popleft()
        if len(hits) >= limit:
            retry_after = max(1, math.ceil(window - (now - hits[0])))
            return retry_after
        hits.append(now)
    return 0


@asynccontextmanager
async def lifespan(app):
    global state, STARTED_AT
    STARTED_AT = monotonic()
    state = store.load()
    followup_checked.clear()
    fix_started.clear()
    repo_maps.clear()
    with _rate_lock:
        _rate_hits.clear()
    llm.set_agent(state.agent, state.api_key, state.api_model)
    for game in state.games.values():
        game.running = 0
        for issue in game.issues:
            issue.working = None
    yield


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/"):
        ip = _client_ip(request)
        total_limit = _rate_limit("BR_RATE_LIMIT", 180)
        retry = _check_rate_limit(ip, "all", total_limit)
        if not retry and request.method in ("POST", "PUT", "PATCH", "DELETE"):
            write_limit = _rate_limit("BR_WRITE_RATE_LIMIT", 60)
            retry = _check_rate_limit(ip, "write", write_limit)
        if retry:
            return JSONResponse(
                {"detail": "Too many requests. Please slow down and try again shortly."},
                status_code=429,
                headers={"Retry-After": str(retry)},
            )
    return await call_next(request)


@app.get("/health")
def health():
    state_dir = Path(os.getenv("BR_STATE", "state"))
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        writable = os.access(state_dir, os.W_OK)
    except OSError:
        writable = False
    mode = "mock" if os.getenv("BR_MOCK") == "1" else "live"
    return {
        "status": "ok" if writable else "degraded",
        "mode": mode,
        "uptime_s": max(0, int(monotonic() - STARTED_AT)),
        "games": len(state.games),
        "state_writable": writable,
        "repo_locked": os.getenv("BR_REPO_LOCK") == "1",
    }


@app.get("/api/shots/{game_id}/{shot_name}")
def get_shot(game_id: str, shot_name: str):
    if game_id not in state.games or not SAFE_SHOT.fullmatch(shot_name):
        raise HTTPException(404, "Screenshot not found.")
    shots_dir = (ROOT / "data" / game_id / "shots").resolve()
    target = (shots_dir / shot_name).resolve()
    if not target.is_relative_to(shots_dir) or not target.is_file():
        raise HTTPException(404, "Screenshot not found.")
    return FileResponse(target, media_type="image/png", headers={"Cache-Control": "public, max-age=3600"})


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    return JSONResponse({"detail": "Invalid request body."}, status_code=400)


def held_preview(text: str) -> str:
    preview = text.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    preview = "".join(char for char in preview if unicodedata.category(char) not in {"Cc", "Cf"})
    return preview[:200] + "…" if len(preview) > 200 else preview


def repo_index(game) -> tuple[int, list[dict]]:
    build_map = game.code and game.fmap
    cached = repo_maps.get(game.id)
    key = (game.repo, build_map)
    if cached is None or cached[0] != key:
        repo = ROOT / game.repo
        if build_map:
            links = codesearch.file_links(repo)
            entries = [
                {**entry, "links": links.get(entry["file"], [])}
                for entry in codesearch.feature_map(repo)
            ]
            index = (len(entries), entries)
        else:
            index = (codesearch.source_file_count(repo), [])
        cached = repo_maps[game.id] = (key, index)
    return cached[1]


def view(state: State) -> dict:
    """Build the complete API state from the saved state."""
    game = state.games[state.cur]
    games = []
    for item in state.games.values():
        row = item.model_dump(include={
            "id", "name", "stage", "chan", "repo", "discord", "code", "fmap", "imported", "ran",
        })
        row.update(files=repo_index(item)[0],
                   reports=len(item.reports), issues=len(item.issues))
        games.append(row)
    issues = []
    membership = {}
    for issue in sorted(game.issues, key=lambda issue: -issue.score):
        row = issue.model_dump(exclude_none=True, exclude={
            "reports": {"__all__": PRIVATE_REPORT_FIELDS},
            "code": {"variants": {"__all__": {"title"}}},
        })
        started = fix_started.get((game.id, issue.id))
        if started is not None:
            row["working"] = max(1, int(monotonic() - started))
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
        "map": repo_index(game)[1],
        "held": [
            {"id": report.id, "text": held_preview(report.text), "chars": len(report.text),
             "chan": report.chan, "reason": report.held}
            for report in game.held
        ],
        "guard": guard.limits(),
        "replies": {
            stage: {**texts, **{lang: translations[stage]
                                for lang, translations in game.replies.items()
                                if lang not in texts and stage in translations}}
            for stage, texts in notify.REPLIES.items()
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
        game = state.games[state.cur]
        now = monotonic()
        if game.discord and now - followup_checked.get(game.id, -math.inf) > 5:
            followup_checked[game.id] = now
            previous = [(issue, issue.followup) for issue in game.issues]
            try:
                messages = discord.fetch_followups(game.chan, game.last_seen)
                for message in messages:
                    notify.take_followup(game, message)
            except Exception as exc:
                for issue, followup in previous:
                    issue.followup = followup
                bad(f"Could not check for feedback : {exc}")
            if messages:
                game.last_seen = messages[-1]["id"]
                return save_view()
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


def resolve_repository(source: str) -> str:
    match = GITHUB.fullmatch(source)
    if match:
        target = (Path(os.getenv("BR_STATE", "state")) / "repos" / f"{match[1]}-{match[2]}").resolve()
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://github.com/{match[1]}/{match[2]}.git"
            try:
                subprocess.run(
                    ["git", "clone", "--depth", "1", "--quiet", url, str(target)],
                    check=True, capture_output=True, timeout=180,
                )
            except (OSError, subprocess.SubprocessError):
                if target.exists():
                    shutil.rmtree(target, onexc=remove_readonly)
                bad("Could not clone that repository.")
        return str(target)
    folder = Path(source.strip('"')).expanduser()
    if not folder.is_absolute():
        folder = ROOT / folder
    if not folder.is_dir():
        bad("That folder does not exist.")
    return str(folder.resolve())


@app.post("/api/games/{game_id}/repo")
def connect_repository(game_id: str, body: dict | None = Body(default=None)):
    with lock:
        game = require_game(game_id)
        source = (body or {}).get("source")
        wanted = (body or {}).get("map")
        if "map" in (body or {}) and not isinstance(wanted, bool):
            bad("Specify whether to build the feature map.")
        if source is not None:
            if not isinstance(source, str) or not source.strip():
                bad("Enter a folder path or a GitHub address.")
            if os.getenv("BR_REPO_LOCK") == "1":
                bad("Other repositories are turned off on this deployment.")
            idle()
            if any(issue.code.origin is not None for issue in game.issues):
                bad("This game already has code findings. Start over before switching the repository.")
            repo = resolve_repository(source.strip())
            if not codesearch.source_file_count(repo):
                bad("No readable source files in that folder.")
            game.repo = repo
        if wanted is not None:
            game.fmap = wanted
        game.code = True
        repo_maps.pop(game.id, None)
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


@app.post("/api/held/{rid}/release")
def release_held(rid: str):
    with lock:
        game = require_game(state.cur)
        idle()
        for index, report in enumerate(game.held):
            if report.id == rid:
                game.held.pop(index)
                report.held = ""
                report.cleared = True
                game.reports.append(report)
                game.imported = True
                return start_run(game) if game.ran else save_view()
        raise HTTPException(404, "Held message not found.")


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
        repo_maps.clear()
        fresh = store.reset()
        for field in State.model_fields:
            setattr(state, field, getattr(fresh, field))
        llm.set_agent(None)
        followup_checked.clear()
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


@app.post("/api/issues/{issue_id}/find-code")
def find_code(issue_id: str):
    with lock:
        game, issue = require_issue(issue_id)
        if not game.code:
            bad("Connect a repository first.")
        if issue.state != 1:
            bad("Confirm the merge before finding code.")
        started = monotonic()
        draft = issue.model_copy(deep=True)
        repo = ROOT / game.repo
        try:
            origin = codesearch.find_origin(draft, repo)
            if origin is not None:
                draft.code.origin = origin
                recommended, pattern = variants.recommend(draft, repo)
        except Exception as exc:
            bad(f"Could not search the repository : {exc}")
        if origin is None:
            bad("Could not find the line behind this bug.")
        issue.code.origin = origin
        issue.code.variants = []
        issue.rec, issue.pattern, issue.state = recommended, pattern, 2
        record("find-code", started)
        return save_view()


@app.post("/api/issues/{issue_id}/look-ahead")
def look_ahead(issue_id: str, body: dict):
    with lock:
        game, issue = require_issue(issue_id)
        if not game.code:
            bad("Connect a repository first.")
        if issue.route == "person" or issue.manual:
            bad("This issue needs an engineer.")
        if issue.state != 2:
            bad("Find the code before looking ahead.")
        yes = body.get("yes")
        if not isinstance(yes, bool):
            bad("Specify whether to look ahead.")
        started = monotonic()
        if yes:
            repo = ROOT / game.repo
            draft = issue.model_copy(deep=True)
            prefix = "I" if game.id == "sky" else "F"
            next_id = max((int(item.id.split("-")[-1]) for item in game.issues), default=0) + 1
            discovered = []
            try:
                found = variants.look_ahead(draft, repo, game.issues)
                draft.code.variants = found
                for variant in found:
                    if not variant.issue:
                        item = variants.new_issue(draft, variant, repo)
                        item.id = f"{prefix}-{next_id}"
                        triage.grade([item], game.stage, origin=draft)
                        variant.issue = item.id
                        discovered.append(item)
                        next_id += 1
            except Exception as exc:
                bad(f"Could not look ahead : {exc}")
            issue.code.variants = found
            game.issues.extend(discovered)
        issue.ahead = "done" if yes else "skipped"
        issue.state = 3
        record("look-ahead", started)
        return save_view()


@app.post("/api/issues/{issue_id}/variant")
def toggle_variant(issue_id: str, body: dict):
    with lock:
        _, issue = require_issue(issue_id)
        if issue.state != 3:
            bad("This issue is not ready to select variants.")
        if issue.working is not None:
            bad("Wait for the current work to finish.")
        file, on = body.get("file"), body.get("on")
        if not isinstance(file, str) or not isinstance(on, bool):
            bad("Supply a variant file and selection.")
        for variant in issue.code.variants:
            if variant.file == file:
                variant.on = on
                return save_view()
        bad("Variant not found.")


@app.post("/api/issues/{issue_id}/reply")
def reply(issue_id: str, body: dict):
    with lock:
        game, issue = require_issue(issue_id)
        player, stage = body.get("player"), body.get("stage")
        if type(player) is not int or not 0 <= player < len(issue.reports):
            bad("Player not found.")
        if type(stage) is not int or stage not in (1, 2, 3) or stage != notify.stage_of(issue):
            bad("This reply stage is not available.")
        key = f"{player}-{stage}"
        if issue.sent.get(key):
            bad("This reply has already been sent.")
        if ("text" in body and not isinstance(body["text"], str)) or not isinstance(body.get("send", False), bool):
            bad("Invalid reply text or send flag.")
        started = monotonic()
        previous = issue.text.copy()
        if "text" in body:
            issue.text[key] = body["text"]
        if body.get("send"):
            try:
                notify.send(game, issue, player, stage)
            except Exception as exc:
                issue.text = previous
                bad(f"Could not send the reply : {exc}")
        record("send", started)
        return save_view()


@app.post("/api/issues/{issue_id}/reply-all")
def reply_all(issue_id: str):
    with lock:
        game, issue = require_issue(issue_id)
        started = monotonic()
        before = issue.sent.copy()
        try:
            notify.send_all(game, issue)
        except Exception as exc:
            # ponytail: Discord cannot roll back a batch. Keep sent receipts so retries skip them.
            if issue.sent != before:
                store.save(state)
            bad(f"Could not send all replies : {exc}")
        record("send", started)
        return save_view()


@app.post("/api/issues/{issue_id}/followup")
def handle_followup(issue_id: str, body: dict):
    with lock:
        _, issue = require_issue(issue_id)
        action = body.get("action")
        if action not in ("add", "new"):
            bad("Choose how to handle this feedback.")
        if not issue.followup or issue.followup.handled:
            bad("There is no unhandled feedback for this issue.")
        issue.followup.handled = "Added to this issue" if action == "add" else "Made a new report"
        return save_view()


def require_codex_issue(issue_id, step):
    game, issue = require_issue(issue_id)
    if issue.route == "person" or issue.manual:
        bad("This issue needs an engineer.")
    if issue.state != step:
        bad("This issue is not ready for that repair action.")
    return game, issue


def work_directory(game):
    return Path(os.getenv("BR_STATE", "state")) / "work" / game.id


def repair_targets(game, issue, changed_files=()):
    targets = [(issue.code.origin, None)]
    if issue.ahead == "done":
        by_id = {item.id: item for item in game.issues}
        for variant in issue.code.variants:
            related = by_id.get(variant.issue)
            if not variant.on or related is None or related is issue:
                continue
            if variant.file not in changed_files and (
                related.state >= 5 or related.route == "person" or related.manual
            ):
                continue
            targets.append((CodeSpot(file=variant.file, line=variant.line, lines=variant.lines), related))
    return targets


@app.post("/api/issues/{issue_id}/fix")
def fix_issue(issue_id: str):
    with lock:
        game, issue = require_codex_issue(issue_id, 3)
        idle()
        if not game.code:
            bad("Connect a repository first.")
        if issue.code.origin is None:
            bad("Find the code before fixing this issue.")
        spots = [spot for spot, _ in repair_targets(game, issue)]
        repo_dir, work_dir = ROOT / game.repo, work_directory(game)
        draft = issue.model_copy(deep=True)
        key = (game.id, issue.id)
        started = monotonic()
        fix_started[key] = started
        issue.working, issue.error = 1, None
        result = save_view()

        def work():
            try:
                fix = agentfix.run_fix(draft, spots, repo_dir, work_dir)
            except Exception as exc:
                with lock:
                    issue.error = f"Could not fix the issue : {exc}"
                    issue.working = None
                    fix_started.pop(key)
                    store.save(state)
            else:
                with lock:
                    issue.fix, issue.state, issue.working = fix, 4, None
                    fix_started.pop(key)
                    record("fix", started)
                    store.save(state)

        Thread(target=work, daemon=True).start()
        return result


@app.post("/api/issues/{issue_id}/approve")
def approve_fix(issue_id: str):
    with lock:
        game, issue = require_codex_issue(issue_id, 4)
        idle()
        if issue.fix is None or issue.code.origin is None:
            bad("There is no repair to approve.")
        diff_by_file = {}
        lines = None
        for line in issue.fix.diff or []:
            if line.k == "file":
                lines = diff_by_file.setdefault(line.t, [])
            if lines is not None:
                lines.append(line)
        targets = repair_targets(game, issue, diff_by_file)
        try:
            agentfix.approve(issue, work_directory(game))
        except Exception as exc:
            bad(f"Could not approve the repair : {exc}")
        issue.state, issue.fixedBy = 5, "Codex"
        issue.fixed = [spot for spot, _ in targets]
        for spot, related in targets[1:]:
            if related.state >= 5 or related.route == "person" or related.manual:
                continue
            related.state, related.fixedBy = 5, f"Codex, together with {issue.id}"
            if related.ahead is None:
                related.ahead = "none"
            if related.code.origin is None:
                related.code.origin = spot
            related.fixed = [related.code.origin]
            related.fix = issue.fix.model_copy(deep=True, update={"diff": diff_by_file.get(spot.file, [])})
        return save_view()


@app.post("/api/issues/{issue_id}/reject")
def reject_fix(issue_id: str):
    with lock:
        game, issue = require_codex_issue(issue_id, 4)
        idle()
        if issue.fix is None:
            bad("There is no repair to reject.")
        try:
            agentfix.reject(issue, work_directory(game))
        except Exception as exc:
            bad(f"Could not reject the repair : {exc}")
        issue.fix, issue.state = None, 3
        return save_view()


@app.post("/api/issues/{issue_id}/mark-fixed")
def mark_fixed(issue_id: str):
    with lock:
        _, issue = require_issue(issue_id)
        if issue.route == "codex" and not issue.manual:
            bad("Approve the Codex repair instead.")
        if issue.state != 4:
            bad("This issue is not with an engineer.")
        issue.state, issue.fixedBy = 5, "A person"
        return save_view()


app.mount("/", StaticFiles(directory=ROOT / "app/static", html=True))
