# Bug Rojak — Competition Technical Submission

| Property | Value |
| --- | --- |
| Product | Bug Rojak |
| Team | Bug Rojak team |
| Competition & Track | XMUM AI Agent Innovation Competition 2026 — AI-Native Products & Operations |
| Status | Live deployed & production-hardened |
| Primary Live Demo | https://bugrojak.150-109-71-111.sslip.io (public HTTPS mock mode, zero API spend, per-IP rate-limited, `BR_REPO_LOCK=1`) |
| Live Real-Model Instance | https://bugrojak-live.150-109-71-111.sslip.io (team-only, HTTP Basic Auth protected, private `.env.live`) |
| Health & Observability | `GET /health` · `GET /api/metrics` |
| Secondary Mirror | https://bug-rojak-production.up.railway.app (legacy Railway mock demo) |

## Project Overview

**Problem.** Users report bugs across fragmented channels in their native languages — Thai, Malay, Chinese, English, Japanese, and more — and frequently send only a screenshot with an error code or frozen screen. Support teams drown in duplicates, engineers spend hours translating feedback and tracing it back to source code, and users wait without updates.

**Solution.** Bug Rojak executes an end-to-end **Player-to-Code Agent Loop** bounded by **3 explicit Human Gates**. It screens untrusted inbound messages with zero-token security rules and PII redaction, reads multilingual text and screenshots across channels, deduplicates reports into priority-scored issues, maps bugs to source lines using a zero-token static feature map, proactively scans for unreported variant bugs (and remembers past approved bug patterns), prepares isolated branch diffs for human review, and drafts native-language updates at every stage.

**Success Criteria**

- Every legitimate report is linked to an issue — either joining an existing issue while preserving prior progress or starting a new one — while hostile, noisy, or duplicate flood traffic is held back at zero token cost.
- Every money-related issue is locked to `P0` and routed exclusively to an engineer; the repair agent is blocked from patching it at both UI and API layers.
- Uncertain groupings can be confirmed or split by a human (Gate 1), code changes stay on an isolated Git branch until approved (Gate 2), and every user receives replies in their own language only after human release (Gate 3).

**Generalization Beyond Games.** Nothing in the loop is game-specific. A workspace pairs inbound user channels with a code repository. Bug Rojak ships with two synthetic demo games (`Sky Island` and `Forest Rally`) plus **Custom Workspace Creation** (`POST /api/games`) and **Multi-Channel Intake** (Discord, Telegram, App Store, Play Store, Beta Group, Email), allowing the same workflow to handle SaaS support inboxes, mobile store reviews, or firmware field reports.

## System Architecture & Safety Boundaries

The Player-to-Code Loop spans eight stages from multi-channel intake to native-language reply, with three mandatory human checkpoints and isolated runtime boundaries.

![The Bug Rojak loop: eight steps from a Discord report to a reply, with three human gates](loop.svg)

### Core Loop & Post-Hackathon Capabilities (`deploy-and-polish`)

1. **Zero-Token Input Guard, PII Redaction & Security Sandbox (`app/guard.py`, `POST /api/guard/test`)**:
   - Every inbound message is checked before any LLM sees it. Multilingual prompt-injection rules (English, Chinese, Malay, Thai), noise filtering, repeat suppression, and per-author flood caps (`BR_GUARD_PER_AUTHOR` within `BR_GUARD_WINDOW`) hold hostile or low-value messages back at 0 tokens; reviewers can inspect and release any held message.
   - Luhn-validated credit card numbers and email addresses are redacted (`[card number removed]`, `[email removed]`) before persistence or model submission.
   - The Inbox Security Playground lets judges test prompt injection, PII redaction, and flood/repeat blocking live.
2. **Multi-Channel Intake & Screenshot Preview (`POST /api/games/{id}/channels`, `POST /api/games/{id}/ingest`, `GET /api/shots/{game_id}/{shot_name}`)**:
   - Supports Discord, Telegram, App Store, Play Store, Beta Group, and Email with live Inbox channel filters.
   - Synthetic player screenshots — including text-free `R05` (`PAY-302` payment receipt) and `R10` (frozen black-screen spinner) — render inline with click-to-zoom lightbox and strict path-traversal rejection.
3. **Two-Way Gate 1 — Merge & Split (`POST /api/issues/{id}/merge`, `POST /api/issues/{id}/split`)**:
   - Reports scoring below 85% grouping confidence (such as `R14` at 70%) are visually flagged in orange. Reviewers can either confirm the merge or click **Not the same** to split the report into a standalone issue, automatically recalculating priority scores (`triage.recount`).
4. **Zero-Token Feature Map, Code Locator & Look-Ahead Pattern Memory (`app/codesearch.py`, `app/variants.py`, `app/patterns.py`, `GET /api/patterns`)**:
   - Static parsing extracts file summaries, symbol declarations (JS/TS, Python, C#, Go, Rust, Lua), and cross-file references with zero LLM tokens, rendering an interactive graph/tree and narrowing LLM code search to at most 3 candidate files on large repositories (`BR_MAP_MIN`).
   - Variant analysis scans for the same defective call pattern elsewhere in the codebase (detecting unreported `guild.js` alongside `battle.js` from `startup.js`).
   - Pattern memory ships with 4 built-in zero-token code patterns (`scene-before-load`, `missing-bridge-collider`, `css-overflow-clip`, `timer-reset-on-launch`) and automatically extracts and persists a new reusable regex pattern whenever a reviewer approves a fix at Gate 2.
5. **Multi-Provider Agents & Pure-API Headless Linux Patching (`app/llm.py`, `app/agentfix.py`)**:
   - Supports local Codex CLI (`codex exec`), OpenAI Responses API, and any OpenAI-compatible Chat Completions provider via `BR_API_BASE_URL` (DeepSeek, Gemini OpenAI-compatible endpoint, OpenRouter, Ollama/vLLM).
   - Pure-API branch patching writes verified full-file replacements inside an isolated Git workspace copy (`state/work/<game_id>` on branch `codex/fix-<id>`), enabling real-model end-to-end fixes on headless Linux servers without Desktop Codex.
   - The code-editing agent **never receives raw player text** — only a fenced, guard-checked issue title and the selected file paths. Any edit outside the selected files is rejected and discarded.
6. **Observability Dashboard & One-Click Judge Walkthrough (`GET /api/metrics`, `POST /api/demo/setup`)**:
   - `GET /api/metrics` and the Summary view report processed volume, deduplication compression ratio, P0–P3 severity distribution, language & channel mix, average step latency, Gate 1/2/3 pass rates, guard token savings, PII redaction count, and learned bug patterns.
   - A 6-step guided tour bar bootstraps Sky Island (16 multilingual reports + 2 screenshot-only + 3 adversarial samples) in one click for sub-3-minute evaluation.

### Production Linux Deployment Architecture

Bug Rojak runs live on Ubuntu 22.04 LTS with Python 3.12 behind Caddy reverse proxy:

- **Process & State Isolation**: Two separate `systemd` units — `bugrojak-demo.service` (`127.0.0.1:8000`, `BR_MOCK=1`, `BR_REPO_LOCK=1`, `/srv/bug-rojak/state-demo`) and `bugrojak-live.service` (`127.0.0.1:8001`, real models, `/srv/bug-rojak/state-live`) — configured with `Restart=always`, `NoNewPrivileges=true`, `PrivateTmp=true`, `ProtectSystem=strict`, and explicit `ReadWritePaths`.
- **Edge Security & TLS**: Caddy manages automatic Let's Encrypt HTTPS, `Strict-Transport-Security` (1-year `max-age`), `X-Frame-Options`, `Referrer-Policy`, `X-Content-Type-Options: nosniff`, request body size limits (`2MB` demo / `5MB` live), and HTTP Basic Auth on the live real-model host.
- **Rate Limiting & Operations**: Sliding-window per-IP rate limiting (`180 req/min` total, `60 req/min` writes, returning `429 Too Many Requests` with `Retry-After`; `/health` exempt), daily `logrotate` (14-day compressed retention), and daily verified `tar.gz` backups (`deploy/backup-state.sh` with `tar -tzf` integrity verification, `chmod 600`, 14-day retention).

### Who Decides What

| Action | Decided by | The product never |
| --- | --- | --- |
| Merge or split reports | A reviewer confirms merges or splits uncertain reports via **Not the same** (Gate 1). | Treats a flagged low-confidence merge as confirmed without review. |
| Approve a code fix | A reviewer inspects the isolated branch diff and approves or rejects it (Gate 2). Approval also extracts a reusable pattern. | Merges without approval, edits unselected files, or touches the original repository directory. |
| Send player replies | An operator reviews or edits native-language drafts and chooses to send (Gate 3). | Sends any outbound message automatically. |
| Release a held message | A person reviews held items in Inbox and decides whether to release. | Passes blocked injection, flood, or noise text to an LLM automatically. |
| Handle money-related issues | Priority rules lock it to `P0` (+60 Money rule). An engineer receives a hand-off note and owns both code fix and refund decision. | Runs an AI fix on a payment/money issue. |

### Non-Goals

Bug Rojak works alongside existing ticketing systems rather than replacing enterprise project trackers. It deliberately avoids autonomous production deployment, autonomous financial refunds, shell command execution during API patching, and unreviewed customer replies.

## How We Built It

- **On-site parallel build**: Four teammates worked concurrently in separate Codex sessions against shared interface contracts (`docs/API-SPEC.md`, `docs/UI-SPEC.md`, `docs/DEMO-DATA.md`), using Codex for PR review and merging 33 PRs on site.
- **Post-hackathon production hardening**: Added Linux `systemd` + Caddy HTTPS deployment, sliding-window rate limiting, `/health` and `/api/metrics` observability, Gate 1 split, multi-channel intake, custom workspace creation, interactive security sandbox, screenshot preview lightbox, learned bug-pattern memory, OpenAI-compatible multi-provider support, and pure-API Linux branch patching.

## Measured Results

| Metric | Measured Result |
| --- | --- |
| Issues grouped from bundled demo reports | 5 for Sky Island (16 reports -> 5 issues) and 2 for Forest Rally (4 reports -> 2 issues) |
| Unreported bugs caught proactively via Look-Ahead | 1 (`guild.js` detected from `startup.js`, alongside reported `battle.js`; clean `shop.js` & `mailbox.js` skipped) |
| Live **Import** to incremental issue attachment | ~10 seconds (1 s import + 9 s attach, timed in-app) |
| Hostile / empty messages blocked by rule guard | 5 of 5 held at 0 tokens (3 noise, 1 flood, 1 AI prompt injection); 0 false blocks on legitimate demo reports |
| Grouping benchmark on 55 real public bug reports | 17 of 17 automatic merges correct (0 wrong); 26 of 39 duplicate pairs recovered after human Gate 1 review; 55 of 55 languages identified accurately |
| Code localization on bundled demo games | 6 of 6 issue descriptions mapped to the exact file and line |
| Code localization on a 22-file, 275,000-character OSS library | 7 of 8 issue descriptions mapped to the right file |
| Zero-token Feature Map on an external public GitHub repo | 35 files cloned and mapped in under 2 seconds with 0 LLM tokens |
| Static symbol parsers verified | 7 languages (JavaScript, TypeScript, Python, C#, Go, Rust, Lua) |
| Built-in + learned zero-token code patterns | 4 built-in patterns shipped in `app/patterns.py` + automatic rule extraction on every Gate 2 approval |
| Per-IP rate-limiting enforcement | Verified `429 Too Many Requests` with `Retry-After` above threshold; `/health` exempt; isolated per client IP |
| Pull requests merged on site | 33 |
| Automated test suite | 129 automated tests passing (119 core + 10 deployment, security, observability, and workflow tests) |

The 55-report grouping evaluation used anonymized public GitHub issues from the open-source game *Cataclysm: Dark Days Ahead* across English, Thai, Malay, and Chinese (some translated for evaluation), graded against maintainer duplicate labels. That external evaluation set is not stored in this repository.

## Originality, AI Tool Disclosure & Privacy / PNC Compliance

**Originality.** Before the initial hackathon we drafted specifications and rehearsed workflows; zero rehearsal code was carried over. Starting from an empty repository on competition day, all code was authored by the team with Codex and later expanded on `deploy-and-polish`. The concept was inspired by our team lead's earlier personal project (*Hearback*), with zero lines of code reused; only the mascot logo was adapted.

**Transparent Disclosure of AI Models, Agents & Open-Source Libraries.**
- **AI Agent & Model Backends**: Developed with OpenAI Codex CLI (`codex exec`). Runtime supports local Codex CLI, OpenAI Responses API (`https://api.openai.com/v1/responses`), and any OpenAI-compatible Chat Completions endpoint via `BR_API_BASE_URL` (e.g., DeepSeek, Gemini OpenAI-compatible API, OpenRouter, Ollama/vLLM). The public judge URL runs strictly in deterministic mock mode (`BR_MOCK=1`) with zero external model calls.
- **Open-Source Frameworks & Infrastructure**: `fastapi`, `uvicorn`, `httpx`, `pillow`, `pytest`, `pydantic`, React, Arco Design, `htm`, Caddy, `systemd`, and `logrotate`.

**Zero PNC (Private, Sensitive, Confidential) Data Compliance.**
- All bundled bug reports (`data/sky/reports.json`, `data/forest/reports.json`), synthetic screenshots (generated deterministically by `data/make_shots.py`), and sample game repositories (`demo_game/`) are 100% synthetic — zero real player records, private customer logs, or proprietary code are stored in this repository.
- Inbound text is automatically scrubbed for Luhn-valid payment card numbers and email addresses before storage or LLM dispatch.
- Production secrets (`OPENAI_API_KEY`, `DISCORD_BOT_TOKEN`, Basic Auth hashes) reside exclusively in `chmod 600` server files (`.env.live`, `/etc/caddy/bugrojak-live-user.caddy`) outside Git.

## Where This Goes

Multi-channel intake, custom workspaces, learned bug-pattern memory, pure-API headless Linux patching, and full HTTPS deployment with observability are now implemented. Next engineering milestones are live bidirectional OAuth/webhook adapters for App Store Connect, Google Play Console, Telegram Bots, and email support threads, plus automated GitHub Pull Request creation directly from human-approved Gate 2 repair branches.
