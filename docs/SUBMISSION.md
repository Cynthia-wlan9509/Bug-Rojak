| Property | Value |
| --- | --- |
| Product | Bug Rojak |
| Team | Bug Rojak team |
| Date | December 5, 2026 |
| Track | AI-Native Products & Operations / Domain-Specific AI |
| Status | Working demo |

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

```mermaid
flowchart LR
    D["Discord Reports"] --> M["Read & Merge<br/>Human Gate 1"]
    M --> P["Open-Rule Priority"]
    P -->|Money P0| H["Engineer Hand-off"]
    P -->|Eligible Bug| L["Locate Source"]
    L --> A["Look-ahead"]
    A --> F["Isolated Branch Codex Fix<br/>Human Gate 2"]
    H --> R["Multilingual Replies<br/>Human Gate 3"]
    F --> R
    R --> D
```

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

Bug Rojak works alongside existing ticketing systems. The current demo uses Discord and small game repositories. Additional channels and large production repositories are future work.

## How We Used Codex

- Four teammates worked in separate Codex chats. Shared specs set file ownership and interface contracts so development could proceed in parallel.
- We used Codex to review PRs and merged them after review.
- The product uses Codex to locate relevant source, look for the same mistake elsewhere and write an isolated branch fix for review.

## Measured Results

| Metric | Target | Measured |
| --- | --- | --- |
| Live demo duration | Within the allotted demo time | [TBD] |
| Issues grouped from the demo reports | 5 for Sky Island and 2 for Forest Rally | [TBD] |
| Bugs found before a player reported them | 1 | [TBD] |
| Time from **Import** to a live report joining an existing issue | Record elapsed seconds for one successful merge | [TBD] |
| Team Codex usage | Record total usage across all four teammates | [TBD] |

## Originality & Honest Declaration

Before the competition, we prepared only written design specifications. Starting at 10:00 on competition day, we used Codex to write all project code from scratch in an empty repository. Our team lead's personal project Hearback inspired the idea. We reused zero lines of its code.

We used the open-source libraries fastapi, uvicorn, httpx, pillow, pytest, React, Arco Design and htm. All bundled demo reports and screenshots are synthetic samples.
