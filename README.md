# Bug Rojak · End-to-End Player-to-Code Agent Loop

**Every bug report. Any language. Screened. Triaged. Located. Fixed. Answered.**

Bug Rojak turns noisy multilingual user feedback — including screenshot-only reports — into deduplicated issues, root-cause code locations, proactive look-ahead checks, isolated reviewable patches, and native-language player replies, bounded by **3 explicit Human Gates** and zero-token pre-LLM defenses.

## Online Demo

| Environment | URL | Access & Mode |
| --- | --- | --- |
| **Public Demo (Judges & Reviewers)** | https://bugrojak.150-109-71-111.sslip.io | Open HTTPS · Mock mode (`BR_MOCK=1`, zero API spend), per-IP rate-limited, `BR_REPO_LOCK=1` |
| **Live Real-Model Instance** | https://bugrojak-live.150-109-71-111.sslip.io | Team-only · HTTP Basic Auth protected behind Caddy, private `.env.live` |
| **Health Check** | `GET https://bugrojak.150-109-71-111.sslip.io/health` | JSON liveness, mode, uptime, state writability, repo-lock status (exempt from rate limits) |
| **Observability Metrics** | `GET https://bugrojak.150-109-71-111.sslip.io/api/metrics` | Compression ratio, P0–P3 distribution, gate pass rates, guard savings, learned patterns |
| **Secondary Mirror (Legacy)** | https://bug-rojak-production.up.railway.app | Backup Railway mock demo |

> **Fastest way to evaluate (under 3 minutes):** Open the public HTTPS demo and launch the **One-Click Guided Walkthrough** bar at the top of the UI (`POST /api/demo/setup`). It loads the full Sky Island scenario (16 multilingual reports, 2 screenshot-only reports, and 3 adversarial security samples) and guides you through all 6 highlights. See [docs/DEMO-SCRIPT.md](docs/DEMO-SCRIPT.md) for the timed walkthrough script and operator checklist.

## Why It Exists

Players report bugs in Thai, Malay, Chinese, English, Japanese, and other languages — often attaching only a screenshot with an error code or frozen screen. Support teams drown in duplicates, while engineers lose hours translating screenshots and tracing reports back to source files. Bug Rojak closes the entire loop from raw channel message to reviewed code patch and native-language status update without handing autonomous write access to untrusted user text.

## System Architecture

### 8-Step Player-to-Code Loop & 3 Human Gates

![The Bug Rojak loop: eight steps from a report to a reply, with three human gates](docs/loop.svg)

People resolve uncertain merges or splits (**Gate 1**), approve or reject isolated branch diffs (**Gate 2**), and review before sending native-language replies (**Gate 3**).

### Production Stack & Dataflow

```mermaid
flowchart LR
    subgraph Clients["Channels & Judges"]
        CH["Multi-Channel Intake (Discord, Telegram, Stores, Beta, Email)"]
        UI["Web UI (6-Step Guided Tour + Security Sandbox)"]
    end

    subgraph Edge["Ubuntu 22.04 LTS · Caddy Reverse Proxy"]
        CADDY["Caddy HTTPS (Auto Let's Encrypt, HSTS, Headers, Body Caps)"]
        AUTH["HTTP Basic Auth (Live Only)"]
    end

    subgraph Runtime["Isolated systemd Services (Python 3.12)"]
        RL["Sliding-Window Per-IP Rate Limiter (180/min, 60 write/min)"]
        DEMO["bugrojak-demo.service :8000 (BR_MOCK=1, BR_REPO_LOCK=1)"]
        LIVE["bugrojak-live.service :8001 (Real Agents, .env.live)"]
    end

    subgraph Pipeline["Player-to-Code Loop (Zero-Trust Boundaries)"]
        GUARD["1. Rule Guard + PII Redactor (0 Tokens: Injection, Flood, Luhn/Email)"]
        TRIAGE["2. Multilingual & Vision Triage (Read, Deduplicate, P0-P3 Grade)"]
        G1{"Gate 1: Merge or Split"}
        MONEY["P0 Money Lock -> Engineer Hand-off (No AI Fix)"]
        CODE["3. Zero-Token Feature Map + Code Locator + Look-Ahead"]
        FIX["4. Isolated Git Branch Patch (Codex / Pure-API, Fenced Title Only)"]
        G2{"Gate 2: Approve or Reject Diff"}
        LEARN["Auto-Learn Bug Pattern (app/patterns.py)"]
        G3{"Gate 3: Review & Send Replies"}
    end

    subgraph Ops["State, Observability & Backups"]
        METRICS["GET /health & /api/metrics + Summary Dashboard"]
        STATE["state-demo/ & state-live/ + Daily Verified tar.gz Backups (14d)"]
    end

    CH --> CADDY
    UI --> CADDY
    CADDY --> RL --> DEMO
    CADDY --> AUTH --> LIVE
    DEMO --> GUARD
    LIVE --> GUARD
    GUARD --> TRIAGE --> G1
    G1 -->|"Money Issue"| MONEY --> G3
    G1 -->|"Code Bug"| CODE --> FIX --> G2
    G2 -->|"Approve"| LEARN --> G3
    G2 -->|"Reject"| CODE
    G3 -->|"Native-Language Reply"| CH
    Pipeline --> METRICS
    Pipeline --> STATE
```

## Key Capabilities

- **One-Click 3-Minute Guided Judge Walkthrough (`POST /api/demo/setup`)**: Interactive 6-step tour bar bootstraps Sky Island (16 multilingual reports, 2 screenshot-only reports `R05`/`R10`, and 3 adversarial guard samples) in a single click so reviewers can verify every claim in under 3 minutes.
- **Interactive Security Sandbox (`POST /api/guard/test`)**: Built-in Inbox Security Playground lets anyone fire live Prompt Injection payloads (held back at 0 tokens), Luhn-validated Credit Card numbers & Email addresses (stripped to `[card number removed]` and `[email removed]` before storage or LLM calls), and Flood/Repeat bursts.
- **Screenshot Preview & Zoom Lightbox (`GET /api/shots/{game_id}/{shot_name}`)**: Synthetic player screenshots — including text-free `R05` (`PAY-302` receipt) and `R10` (frozen black-screen spinner) — render inline in Inbox and Issues with click-to-zoom and path-traversal protection.
- **Two-Way Gate 1 — Merge & Split (`POST /api/issues/{id}/split`)**: Uncertain low-confidence reports (such as `R14` flagged in orange at 70% confidence) can be confirmed into the group or split ("Not the same") into a standalone issue with automatic priority recalculation.
- **Multi-Channel Intake (`POST /api/games/{id}/channels`, `POST /api/games/{id}/ingest`)**: Accepts reports across Discord, Telegram, App Store, Play Store, Beta Group, and Email with live Inbox channel filters, routing every ingested item through the Guard and Multilingual Triage loop.
- **Custom Workspace Creation (`POST /api/games`)**: Create new workspaces with any channel mix and repository to demonstrate domain-agnostic operation beyond games.
- **Zero-Token Feature Map & Look-Ahead Pattern Memory (`app/patterns.py`, `GET /api/patterns`)**: Builds a static dependency graph/tree of the codebase without LLM tokens, locates root-cause lines, scans for unreported variant bugs (finding `guild.js` before any player reports it), ships with 4 built-in zero-token patterns (`scene-before-load`, `missing-bridge-collider`, `css-overflow-clip`, `timer-reset-on-launch`), and automatically extracts a reusable pattern rule whenever a human approves a fix at Gate 2.
- **Multi-Provider Agents & Headless Linux Patch Fallback (`app/llm.py`, `app/agentfix.py`)**: Works with local Codex CLI, OpenAI Responses API, or any OpenAI-compatible provider via `BR_API_BASE_URL` (DeepSeek, Gemini OpenAI-compatible endpoint, OpenRouter, Ollama/vLLM). When running in API mode on headless Linux servers without Desktop Codex, `app/agentfix.py` applies verified branch patches via pure JSON API calls inside an isolated Git copy.
- **Observability Dashboard (`GET /api/metrics`)**: Tracks reports processed, deduplication compression ratio, P0–P3 severity mix, language & channel distribution, average step latency, Gate 1/2/3 pass rates, guard token savings, PII redaction count, and learned bug patterns.

## Explicit Safety Boundaries & Non-Goals

- **Untrusted player input**: Every inbound message passes `app/guard.py` before any LLM sees it. Prompt injections (English, Chinese, Malay, Thai patterns), noise, repeats, and floods (`BR_GUARD_PER_AUTHOR` within `BR_GUARD_WINDOW`) are held back at zero token cost; a human can inspect and release any held item.
- **Zero PII persistence**: Luhn-validated credit card numbers and email addresses are stripped before storage or model prompts.
- **Strict isolation of the code-editing agent**: The repair agent never receives raw player text. It receives only a fenced, guard-checked issue title and the explicitly selected source files, edits only those files on a dedicated `codex/fix-<id>` branch inside a separate Git copy (`state/work/<game_id>`), and cannot merge until a human approves the diff at Gate 2. The original repository directory is never modified.
- **Hardcoded P0 Money Lock**: Any issue involving lost money, double charges, refunds, or payment credentials is locked to `P0`, routed exclusively to `→ Person`, and blocked from AI patching at both UI and API layers.
- **Non-goals**: Bug Rojak is designed to work alongside existing issue trackers rather than replace enterprise PM suites, and it never issues refunds, executes arbitrary shell commands during patching, or auto-sends player replies without human confirmation.

## Quick Start (Local Development)

### Windows

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Mock demo mode (zero API cost): double-click start.bat or run:
$env:BR_MOCK="1"; .venv\Scripts\python -m uvicorn app.server:app --host 127.0.0.1 --port 8000
```

### Linux / macOS

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
chmod 600 .env
BR_MOCK=1 .venv/bin/python -m uvicorn app.server:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in your browser.

### Connecting Real Models or Discord

Edit `.env` (never commit real secrets) and set `BR_MOCK=0`:

- **OpenAI Responses API**: set `OPENAI_API_KEY` and `BR_API_MODEL`.
- **OpenAI-Compatible Providers** (DeepSeek, Gemini OpenAI-compat, OpenRouter, Ollama/vLLM): additionally set `BR_API_BASE_URL` (e.g. `https://api.deepseek.com/v1` or `http://127.0.0.1:11434/v1`).
- **Local Codex CLI**: set `CODEX_BIN` (defaults to `codex` on `PATH`).
- **Live Discord Intake**: set `DISCORD_BOT_TOKEN` and `DISCORD_CHANNELS`.
- **Public Deployment Lock**: set `BR_REPO_LOCK=1` to lock repository switching to bundled demo repos.

## Linux Production Deployment (systemd + Caddy)

All production deployment templates live in [`deploy/`](deploy/) and are running live on Ubuntu 22.04 LTS with Python 3.12.

1. **Create isolated environment files** from [`.env.example`](.env.example) and lock permissions:
   ```bash
   cp .env.example /srv/bug-rojak/.env.demo
   cp .env.example /srv/bug-rojak/.env.live
   chmod 600 /srv/bug-rojak/.env.demo /srv/bug-rojak/.env.live
   ```
   - `.env.demo`: `BR_MOCK=1`, `BR_REPO_LOCK=1`, `BR_STATE=/srv/bug-rojak/state-demo`, `BR_RATE_LIMIT=180`, `BR_WRITE_RATE_LIMIT=60`.
   - `.env.live`: `BR_MOCK=0`, `BR_REPO_LOCK=0`, `BR_STATE=/srv/bug-rojak/state-live`, plus private model/Discord credentials.

2. **Install the two isolated `systemd` services** ([`deploy/bugrojak-demo.service`](deploy/bugrojak-demo.service) on `127.0.0.1:8000` and [`deploy/bugrojak-live.service`](deploy/bugrojak-live.service) on `127.0.0.1:8001`):
   - Both units enforce `NoNewPrivileges=true`, `PrivateTmp=true`, `ProtectSystem=strict`, explicit `ReadWritePaths`, `Restart=always`, and boot startup.
   ```bash
   sudo mkdir -p /var/log/bugrojak /srv/bug-rojak/state-demo /srv/bug-rojak/state-live
   sudo cp deploy/bugrojak-demo.service deploy/bugrojak-live.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now bugrojak-demo.service bugrojak-live.service
   ```

3. **Configure Caddy HTTPS reverse proxy** ([`deploy/caddy-bugrojak.snippet`](deploy/caddy-bugrojak.snippet)):
   - Automatic Let's Encrypt TLS certificates, `Strict-Transport-Security`, `X-Frame-Options`, `Referrer-Policy`, `X-Content-Type-Options: nosniff`, `request_body` limits (`2MB` demo / `5MB` live), and `basic_auth` on `bugrojak-live`.
   ```bash
   sudo caddy validate --config /etc/caddy/Caddyfile
   sudo systemctl reload caddy
   ```

4. **Enable log rotation and daily verified state backups**:
   ```bash
   sudo cp deploy/logrotate-bugrojak /etc/logrotate.d/bugrojak
   chmod +x /srv/bug-rojak/deploy/backup-state.sh
   # Daily 03:30 UTC cron archiving state-demo & state-live, verifying via tar -tzf, chmod 600, 14-day retention:
   # 30 3 * * * /srv/bug-rojak/deploy/backup-state.sh
   ```

5. **Verify health, rate limiting, and metrics**:
   ```bash
   curl -fsS https://bugrojak.150-109-71-111.sslip.io/health
   curl -fsS https://bugrojak.150-109-71-111.sslip.io/api/metrics
   ```

## Built with Codex & Verification

- **Parallel multi-agent build**: Four teammates built the initial system in parallel using Codex against shared specs ([`docs/API-SPEC.md`](docs/API-SPEC.md), [`docs/UI-SPEC.md`](docs/UI-SPEC.md), [`docs/DEMO-DATA.md`](docs/DEMO-DATA.md)), merging 33 PRs on site.
- **Automated test suite**: 131 automated tests passing under `pytest` (119 core + 12 deployment, security, observability, and workflow tests).
- **Benchmarks & full technical dossier**: See [`docs/SUBMISSION.md`](docs/SUBMISSION.md) for measured accuracy on 55 anonymized real open-source bug reports, code localization scores, honest tool disclosure, and privacy/PNC compliance.

## Where This Goes

Nothing in Bug Rojak is game-specific. A workspace is simply a set of inbound user channels paired with a code repository. Multi-channel intake, custom workspace creation, learned bug-pattern memory, and pure-API Linux patching are already live on this branch. Next steps are production OAuth/webhook adapters for live App Store Connect, Google Play, Telegram Bot, and support email threads, plus GitHub PR creation directly from approved Gate 2 branches.
