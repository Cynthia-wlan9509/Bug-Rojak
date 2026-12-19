# Bug Rojak — 3-Minute Competition Demo Script & Q&A Guide

> **Language rule:** All live presentations and judge Q&A at the XMUM AI Agent Innovation Competition 2026 are conducted in English. Brief Chinese cues (`[中文提示]`) are included solely for stage coordination between the speaker and operator.

---

## Section 1: 3-Minute Live Demo Script

**Live URL:** `https://bugrojak.150-109-71-111.sslip.io`

### 0:00–0:30 · Hook & Problem
`[中文提示：开场直接展示公网 HTTPS 页面顶部，语速稳，不念 PPT，30 秒内切入痛点]`

> "When a live product breaks across Southeast Asia, users do not file clean English Jira tickets. They post in Thai, Malay, Chinese, and English — or drop a screenshot with zero text and disappear.
>
> Support teams drown in duplicates, engineers waste hours translating screenshots to find one broken line of code, and users hear nothing back.
>
> We built **Bug Rojak** — a live, self-hosted **Player-to-Code Agent Loop** with **three explicit human gates** and zero-token security defenses. Let me show you the full loop in under three minutes."

---

### 0:30–1:15 · One-Click Guided Demo, Security Sandbox & Screenshot-Only Triage
`[中文提示：点顶部一键演示启动 Guided Demo；在 Inbox 依次演示安全沙盒拦截 + PII 脱敏 + 点击 R05/R10 截图放大 + 切渠道标签]`

> "On our live HTTPS deployment, any judge can click **One-Click Guided Demo** to bootstrap *Sky Island*: 16 multilingual reports, two screenshot-only reports with zero text, and three adversarial security samples.
>
> Before any LLM spends a single token, every message hits our deterministic rule guard. Look at the **Inbox Security Sandbox**:
> - A prompt injection trying to override instructions is held back immediately — **zero tokens spent**, and a human can inspect or release it.
> - A report containing a real Luhn-valid credit card number and an email address is automatically scrubbed to `[card number removed]` and `[email removed]` before storage or model prompts.
> - Flood and repeat bursts are rate-gated per author.
>
> Now look at the clean reports: Thai, Malay, Chinese, English across **multi-channel tabs** — Discord, Telegram, App Store, Play Store, Beta Group, and Email. Click **R05** and **R10**: zero text, just screenshots. Bug Rojak renders them inline with click-to-zoom and reads both the `PAY-302` receipt error and the frozen black-screen spinner."

---

### 1:15–1:50 · Gate 1 (Two-Way Merge & Split) + P0 Money Lock
`[中文提示：切到 Issues 页；先点每日奖励里的橙色 70% R14 展示可拆分，再点 P0 付费问题展示强制交给人]`

> "After triage, 16 multilingual reports compress into **5 deduplicated issues**.
>
> That brings us to **Human Gate 1**. On *Daily reward timer resets*, report `R14` is flagged in orange at **70% confidence** because it could be a timezone issue instead of a relaunch bug. Gate 1 is two-way: a reviewer can confirm the merge, or click **Not the same** to split `R14` into a standalone issue with instant priority recalculation.
>
> Now look at our **P0** issue — *Paid for gems but nothing arrived* (`R01` through `R05`, including the screenshot-only receipt). Our transparent rubric adds **+60 points** for money impact, locks it to **P0**, locates `wallet.js:5`, and hard-blocks AI repair. The only action is **Hand off to an engineer** — an agent never touches billing or refund logic."

---

### 1:50–2:30 · Zero-Token Feature Map, Proactive Look-Ahead, Gate 2 & Pattern Memory
`[中文提示：切到 Repository 扫一眼 0-token 功能地图；回 Issues 点启动黑屏 -> Find in code -> Look ahead 重点指出未上报的 guild.js -> Run fix -> Approve fix 触发自动学习模式]`

> "Next, let's fix the **P1** *Startup black screen* (`R06`–`R10`). First, in **Repository**, Bug Rojak builds a **Feature Map** — a dependency graph and tree parsed statically from the source with **zero LLM tokens**, narrowing code search on large repos before an agent reads files.
>
> Back on the issue, **Find in code** pinpoints `startup.js:4`: `showScene("home")` runs before `assets.load("home")`.
>
> Now watch **Look ahead**. Using variant analysis, Bug Rojak finds the exact same call-order bug in two more files: `battle.js`, which one player reported in Chinese, and **`guild.js`** — **which no player has reported yet**. It leaves the valid `shop.js` and `mailbox.js` untouched.
>
> We trigger the fix on an isolated Git branch (`codex/fix-I-2`) inside a separate workspace copy — the original repo is never touched, and the code-editing agent **never sees raw player text**, only a fenced issue title and the 3 selected files.
>
> At **Human Gate 2**, we inspect the 3-file diff and click **Approve fix**. Approval merges the branch into the working copy **and automatically extracts a reusable bug pattern** into `app/patterns.py`, so future scans catch this mistake at zero token cost."

---

### 2:30–3:00 · Gate 3 Multilingual Replies, Observability & Close
`[中文提示：切 Replies 展示多语言草稿发送，切 Summary 展示可观测面板，最后 10 秒稳健收尾]`

> "At **Human Gate 3**, **Replies** drafts stage-by-stage updates — *Received*, *Cause found*, and *Fixed* — in every player's native Thai, Malay, Chinese, or English, with an English preview for the operator. Nothing sends until a human clicks **Send**.
>
> Finally, our **Summary Observability Dashboard** (`/api/metrics`) shows compression ratio, P0–P3 mix, Gate 1, 2, and 3 pass rates, guard token savings, PII redactions, and learned bug patterns.
>
> Bug Rojak is live on hardened Linux HTTPS today, supports custom workspaces for any product beyond games, and proves that AI agents belong inside clear human and security boundaries. Thank you — we are ready for your questions."

---

## Section 2: Click-by-Click Operator Checklist

### Pre-Flight (2 Minutes Before Stage)
1. Open `https://bugrojak.150-109-71-111.sslip.io` in a clean browser window (100% zoom, bookmarks bar hidden). On a 1280×720 projector, click **`Hide guide`** before Beat 6 so the graph fits without scrolling.
2. Confirm `GET https://bugrojak.150-109-71-111.sslip.io/health` returns `{"status":"ok","mode":"mock","state_writable":true,"repo_locked":true}`.
3. Switch UI language toggle at top-right to **`EN`**.
4. Click **`Start over`** at top-right so the demo begins from a completely clean state. It opens on **Dilee ERP**; for the Sky Island script below, pick **Sky Island** in the top-left selector first.
5. Keep a second tab pre-loaded to `https://bugrojak.150-109-71-111.sslip.io/api/metrics` (for Q&A if a judge asks about live telemetry) and have the offline fallback ready: double-click `F:\Bug rojak\离线备用-模拟模式.cmd` (runs `start.bat mock` on port `8000`, Discord turned off).

### Exact On-Stage Click Order

| Beat | Page | Exact Click / Action | Visual Check Before Moving On |
| --- | --- | --- | --- |
| 1 | Top Bar | Click **⚡ One-Click 3-Min Demo** (triggers `POST /api/demo/setup`) | 6-step judge tour bar active; Sky Island loaded with 16 multilingual reports + 2 held security samples (injection & noise) + 1 PII-redacted App Store payment report |
| 2 | Inbox | Open **Security Sandbox** (`POST /api/guard/test`): click prompt-injection preset, then PII preset (Luhn card + email) | Prompt injection flagged `Held · 0 tokens`; card/email scrubbed to `[card number removed]` / `[email removed]` |
| 3 | Inbox | Click screenshot thumbnails on **`R05`** (`PAY-302`) and **`R10`** (black screen), then click channel tabs | Lightbox opens crisp PNG preview; channel tabs show Discord / Telegram / App Store / Play Store / Beta / Email |
| 4 | Issues | Select **The daily reward resets when I reopen the game** -> point to orange **`70%`** badge on **`R14`** -> click **`Not the same · Split R14`** (or show split + confirm) | `R14` splits into its own issue (`POST /api/issues/{id}/split`) and score recalculates |
| 5 | Issues | Select **P0 · Paid for gems but the gems never arrived** -> **`Confirm merge`** -> **`Find in code`** -> **`Hand off to an engineer`** | Priority shows `P0` (+60 Money); `wallet.js:5` shown; `→ Person` hand-off note generated (no AI Fix button) |
| 6 | Repository | Click **`Repository`** in sidebar -> hover graph nodes (`startup.js`, `battle.js`, `guild.js`) -> toggle **Graph / Tree** | Interactive 0-token dependency graph with bug highlights |
| 7 | Issues | Select **P1 · After the logo disappears the screen stays black. Cannot enter the game** -> **`Confirm merge`** -> **`Find in code`** | Pinpoints `startup.js:4` (`showScene("home")` before `assets.load("home")`) |
| 8 | Issues | Click **`Look ahead`** | Finds `battle.js` (reported `R11`) and `guild.js` (**Not reported yet · found before any player**) |
| 9 | Issues | Click **`Run Codex fix · 3 places`** -> inspect 3-file diff -> click **`Approve fix`** | Branch `codex/fix-I-2` diff shows `startup.js`, `battle.js`, `guild.js`; Gate 2 approves & logs learned pattern |
| 10 | Replies | Click **`Open replies`** -> switch player tabs (`TH`, `MS`, `ZH`, `EN`) -> click **`Send all N drafts`** | Native-language drafts + English operator preview marked `Sent` |
| 11 | Summary | Click **`Summary`** in sidebar | Shows compression ratio, P0–P3 distribution, Gate 1/2/3 pass rates, guard savings, PII count, learned patterns |

### Fallback & Recovery Steps
- **Shared demo modified mid-pitch by another viewer:** Click **`Start over`**, then click **One-Click Guided Demo** again — full state rebuilds in under 2 seconds.
- **Venue Wi-Fi hiccup:** Double-click `离线备用-模拟模式.cmd` and switch to `http://127.0.0.1:8000` (`BR_MOCK=1`, identical code and data, Discord turned off); keep presenting without breaking cadence.
- **Judge asks to see real-LLM execution:** Open the team-only `https://bugrojak-live.150-109-71-111.sslip.io` tab (Caddy Basic Auth, top bar shows `deepseek-flash connected`). Click **`Start over`** -> **One-Click 3-Min Demo**: DeepSeek-V4.1-Flash really reads all 18 reports, including the two screenshot-only ones (about 22 s on a cold run, a few seconds when the same prompts are cached). Then send the **Japanese Report** preset from the Security Sandbox: it is translated and joins the black-screen issue in a few seconds, and Japanese reply drafts are generated.

### Dilee ERP + SWLink (public demo and offline launcher)
`BR_OFFLINE_EXTRAS=1` is set on the public demo (`.env.demo`) and in `离线备用-模拟模式.cmd`. It adds a **Dilee ERP** workspace (opened first) and an **SWLink** page. SWLink is our own community bot, running live for our games; the page shows sample data and never touches the live bot.

Positioning line: *"Bug Rojak fixes bugs in code. Games are one source; here is a manufacturing ERP built by our teammate."*

| Beat | Click | What judges see |
| --- | --- | --- |
| E1 | **Start over** -> **⚡ One-Click 3-Min Demo** (Dilee ERP is selected) | 14 staff reports in ZH / MS / EN from chat, Telegram, email and the beta group; 2 held by the guard; card and email redacted |
| E2 | Inbox: click thumbnails **E01** and **E09** | Material issue posted with steel plate stock at -120; receivable reconciliation `✗ 0.01` |
| E3 | Issues: **Material issue lets steel plate stock go to -120** -> **Not the same · Split E04** | E04 (count sheet shows last month's figures) becomes its own issue |
| E4 | **P0 · Foreign-currency invoice leaves the receivable 0.01 short** -> **Confirm merge** -> **Find in code** -> **Hand off to an engineer** | `customer-payment.ts:7` uses `Number(amount) * Number(rate)` then `toFixed(2)`: SGD 2,468.15 × 3.3 books 8,144.89 instead of 8,144.90. Money, so Codex may not touch it |
| E5 | Stock issue -> **Confirm merge** -> **Find in code** -> **Look ahead** | `material-issue.ts:6` deducts stock before checking it; the same order in `finished-goods-outbound.ts` (already reported, E-3) and `production-replenishment.ts` (**not reported yet**) |
| E6 | **Run Codex fix · 3 places** -> **Approve fix** -> **Open replies** -> **Send all** | One diff swaps check and deduct in all three files; staff told in their own language |
| E7 | **Arrival report export shows the date one day earlier** -> **Confirm merge** -> **Find in code** -> **Fix this line only** -> **Run Codex fix · 1 place** -> **Approve fix** | `toISOString().slice(0, 10)` replaced with a Kuala Lumpur time-zone date |
| E8 | Sidebar **SWLink** (or guide pill **7. SWLink Community**) | Personas with ignore / draft / auto-reply per channel and a 60/hour cap; supporter order claim (second claim refused, owner notified); device codes (same device, same code; per-player limit); player overview; approval queue where only a human approves; tag auto-replies; one bot for two games; propose-only MCP tools. All demo data, nothing is sent |

To run the rehearsed Sky Island script offline, pick **Sky Island** in the top-left selector first, then **One-Click 3-Min Demo**.

---

## Section 3: Judge Q&A Prep (10 Realistic Tough Questions)

### 1. Why not just use an LLM chat or a Jira/Discord plugin?
A chat wrapper or ticketing plugin only summarizes text into another backlog item; it stops before the code and cannot enforce safety invariants. Bug Rojak connects the entire closed loop — zero-token screening, cross-language screenshot triage, static dependency mapping, proactive variant scanning, isolated Git branch patching, and native-language user replies — with hardcoded gates between every risky transition.

### 2. How do you prevent prompt injection from modifying production code?
We enforce **defense in depth** across four boundaries:
1. `app/guard.py` screens every inbound message with multilingual injection rules at 0 tokens before any LLM reads it.
2. The code-editing agent (`app/agentfix.py`) **never receives raw player text** — only a short, guard-checked, fenced (`<<< ... >>>`) issue title and explicitly listed file paths.
3. Edits happen inside a separate Git copy on branch `codex/fix-<id>`, and any change outside the selected files is automatically rejected and discarded via `git diff --cached`.
4. Nothing merges until a human reviews the diff at Gate 2, and the original repository directory is never touched.

### 3. How do you handle false merges or LLM hallucinations?
First, grouping assigns per-report confidence scores (0–100) with explicit reasoning; any report below 85% (such as `R14` at 70%) is highlighted in orange for mandatory Gate 1 review, where a human can split it (`POST /api/issues/{id}/split`) and trigger automatic priority recalculation. Second, if code lookup cannot anchor a bug to a verified file and line in the repository, code work halts cleanly instead of guessing. Third, on 55 anonymized real open-source reports from *Cataclysm: Dark Days Ahead*, automatic merges achieved **17/17 precision (0 false merges)**, with ambiguous pairs escalated to Gate 1.

### 4. What happens with billing, payment, or refund bugs?
Any issue involving lost money, double charges, refunds, or payment safety receives `+60` Money points in `app/triage.py`, locking it to **P0** and setting `route = "person"`. Both the UI and backend API (`require_codex_issue` in `app/server.py`) reject any AI fix or look-ahead request on money issues; Bug Rojak locates the relevant code (`wallet.js:5`), generates a concise engineering hand-off note, and waits for a human engineer to fix delivery and authorize refunds.

### 5. How does it scale to large repositories without blowing token budgets?
Three mechanisms keep token usage bounded:
1. `app/guard.py` drops noise, floods, repeats, and injections at **0 tokens** before triage.
2. `app/codesearch.py` parses symbols and cross-file imports statically at **0 tokens** (mapped a 35-file GitHub repository in under 2 seconds). When a repo exceeds `BR_MAP_MIN` (default 60,000 characters), the model first picks at most **3 candidate files** from the compact feature map before reading source lines.
3. `app/patterns.py` caches built-in and Gate 2 learned bug patterns for **0-token regex scanning**, and `app/llm.py` content-hashes prompts and images to cache repeat LLM calls locally.

### 6. Why does the public URL run in mock mode instead of calling a live LLM?
Exposing an unauthenticated public endpoint wired to paid LLM keys invites abuse and quota exhaustion during open judging. We deliberately deploy **two isolated systemd services** behind Caddy: `bugrojak.150-109-71-111.sslip.io` runs deterministic `BR_MOCK=1` with `BR_REPO_LOCK=1` and per-IP rate limiting so every judge can test the full workflow reliably at zero cost, while `bugrojak-live.150-109-71-111.sslip.io` runs real models behind Caddy Basic Auth with private `.env.live` credentials and supports live OpenAI, Codex CLI, or any OpenAI-compatible provider (`BR_API_BASE_URL`).

### 7. How do you verify patches do not break other files or corrupt the repository?
`app/agentfix.py` copies the repository into an isolated workspace (`state/work/<game_id>`) with `core.hooksPath=/dev/null` and creates a fresh branch `codex/fix-<id>`. After Codex CLI or the pure-API patcher writes changes, the server verifies that `HEAD` and branch name did not drift, checks `git diff --cached --name-only` to guarantee **zero files outside the approved targets** were touched, discards the branch immediately on any violation, and requires human Gate 2 approval before a fast-forward merge into the working copy.

### 8. Does this work beyond games?
Yes. Nothing in the triage, code search, variant analysis, pattern memory, or reply loop is game-specific. A workspace is simply inbound channels plus a repository. Users can create custom workspaces (`POST /api/games`), connect any local folder or public GitHub URL (when unlocked), and ingest reports across Discord, Telegram, App Store, Play Store, Beta Group, and Email (`POST /api/games/{id}/ingest`) — making it directly usable for SaaS products, mobile apps, or developer tools.

### 9. How do you evaluate accuracy and measure system reliability?
We combine offline benchmarks, automated tests, and runtime observability:
- **Benchmarks**: 55 anonymized real GitHub issues (17/17 auto-merge precision, 0 wrong; 55/55 language accuracy), 6/6 demo code localization, 7/8 localization on a 22-file 275k-char OSS library, and 5/5 hostile-input guard recall.
- **Automated suite**: 119 core tests plus expanded deployment, security, observability, and workflow tests run via `pytest`.
- **Live telemetry**: `GET /health` and `GET /api/metrics` expose uptime, compression ratio, step latencies, Gate 1/2/3 pass rates, guard token savings, and PII redactions in real time.

### 10. How do you handle privacy/PNC compliance and cost sustainability?
Zero Private, Sensitive, or Confidential (PNC) data exists in this repository: all demo reports, screenshots (`data/make_shots.py`), and game source files are 100% synthetic, and the external 55-report benchmark used anonymized public GitHub issues not stored here. At runtime, `app/guard.py` strips Luhn-valid credit cards and email addresses before storage or LLM dispatch, secrets live only in `chmod 600` `.env.live` files outside Git, and daily verified `tar.gz` backups are restricted to `chmod 600`. For cost sustainability, zero-token screening, static feature mapping, SHA-256 prompt caching, learned regex patterns, and pluggable open-weight/OpenAI-compatible models (`BR_API_BASE_URL`) keep marginal per-ticket cost minimal.
