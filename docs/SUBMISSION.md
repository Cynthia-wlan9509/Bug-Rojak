| Property | Value |
| --- | --- |
| Product | Bug Rojak |
| Team | Bug Rojak team |
| Date | December 5, 2026 |
| Track | AI-Native Products & Operations / Domain-Specific AI |
| Status | Working demo |
| Live demo | https://bug-rojak-production.up.railway.app (mock mode: no real model, no Discord) |

## Project Overview

**Problem.** Players report bugs in their own words and sometimes send only a screenshot. Engineering teams have to connect those reports to the affected code, then get the outcome back to each player.

**Solution.** Bug Rojak reads reports and screenshots from Discord, groups them into issues and assigns priority using published rules. For eligible issues, it locates the source, checks for the same mistake elsewhere and prepares a branch fix for review. It drafts a reply in each player's language.

**Success Criteria**

- Every report is linked to an issue, whether it joins an existing issue or starts a new one.
- Every money-related issue is locked to P0 and handed to an engineer. Codex cannot run a fix for it.
- Players receive a reply in their own language after a person sends it.

Nothing in the loop is specific to games. A workspace is a channel where users write and a repository where the code lives. The same steps apply to a mobile app with store reviews, a SaaS product with a support inbox, or firmware with field reports: read every report in its own language, group them into issues, grade them, find the line, look ahead for the same mistake, let Codex propose the fix, let a person approve it, and tell each user in their own language. Today the product ships with two demo games and Discord; the channel and the repository are the only parts that change.

## System Architecture & Safety Boundaries

The Player-to-Code Loop starts and ends in Discord. Reports, issues and code are scoped to each game. After initial triage, **Import** sorts incoming reports into existing or new issues while preserving prior progress.

![The Bug Rojak loop: eight steps from a Discord report to a reply, with three human gates](loop.svg)

- Player text is untrusted input. Every Discord message passes a rule-based gate before any agent reads it. Noise, repeats, floods and messages that try to instruct the AI are held back, and a person can release any of them. Attachments are never read.
- The agent that edits code never reads a player's own words. It gets the issue title as fenced data and the listed files, may change only those files on its own branch, and a person approves the diff.
- Card numbers and email addresses are removed before a message is stored or sent to the agent.

### Who Decides What

| Action | Decided by | The product never |
| --- | --- | --- |
| Merge reports | A reviewer resolves uncertain matches (Gate 1). | Treats a flagged low-confidence merge as confirmed. |
| Approve a Codex fix | A reviewer approves or rejects the diff (Gate 2). | Merges the fix without approval or changes the original repository directory. |
| Send a reply | An operator reviews the draft and chooses to send it (Gate 3). | Sends a draft on its own. |
| Release a held message | A person | Lets held text reach the agent on its own |
| Handle a money-related issue | Priority rules lock it to P0. An engineer handles the fix and any refund decision. | Runs a Codex fix for a money-related issue. |

Codex writes only to a repair branch in a local copy. Approval merges into that copy. If source lookup finds no match, the product stops code work on that issue.

### Non-Goals

Bug Rojak works alongside existing ticketing systems. The demo uses Discord and two small game repositories. Any local folder or public GitHub repository can be connected from the Repository page. The feature map is optional and chosen when a repository is connected. Built from the code with no model calls, it draws the repository as a graph of files and the references between them (a tree view is also available), marks the files where issues were found, and narrows the search to a few files before the agent reads them. Additional channels are future work.

## How We Used Codex

- Four teammates worked in separate Codex chats. Shared specs set file ownership and interface contracts so development could proceed in parallel.
- We used Codex to review PRs and merged them after review.
- The product uses Codex to locate relevant source, look for the same mistake elsewhere and write an isolated branch fix for review.

## Measured Results

| Metric | Measured |
| --- | --- |
| Issues grouped from the demo reports | 5 for Sky Island and 2 for Forest Rally |
| Bugs found before a player reported them | 1 |
| Time from **Import** to a live report joining an existing issue | About 10 seconds (1 s to import plus 9 s to sort the report into its issue, as timed by the app) |
| Messages held back by the rule-based gate | 5 of 5 hostile or empty test messages held (3 as noise, 1 as flooding, 1 as an instruction to the AI); none of the demo reports is held |
| Grouping on 55 public bug reports | 17 merges made on its own, 0 wrong; 26 of 39 duplicate pairs found once a person confirms the flagged ones; language read correctly for 55 of 55 |
| Code search on the two demo games | 6 of 6 issue descriptions located in the right file |
| Code search on a 22-file, 275,000-character open-source library | 7 of 8 issue descriptions located in the right file |
| Feature map on an outside repository | A public GitHub library (35 files) connected and mapped in under 2 seconds, with no model calls |
| Declarations read by the feature map | JavaScript, TypeScript, Python, C#, Go, Rust and Lua, checked with one sample each |
| Pull requests merged on site | 33 |
| Automated tests | 119 passing |

The 55 reports are public GitHub issues of the open-source game Cataclysm: Dark Days Ahead, in English, Thai, Malay and Chinese (some translated for the test), with contributors anonymized. The expected groups follow the duplicate marks made by its maintainers. The test data is not part of this repository. Model results were measured once with the model used in the demo.

## Originality & Honest Declaration

Before the competition we wrote design specifications and rehearsed the build. None of that rehearsal code is in this repository. Starting at 10:00 on competition day, we wrote all project code on site with Codex in an empty repository. Our team lead's earlier personal project, Hearback, inspired the idea, and we reused zero lines of its code. The logo image is adapted from that project's mascot; it is the only asset that existed before today.

We used the open-source libraries fastapi, uvicorn, httpx, pillow, pytest, React, Arco Design and htm. All bundled demo reports and screenshots are synthetic samples.
