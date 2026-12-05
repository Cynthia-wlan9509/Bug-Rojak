# Bug Rojak · End-to-End Player-to-Code Loop

**Every bug report. Any language. Read. Fixed. Answered.**

## Why It Exists

Players report bugs in their own language, sometimes with just a screenshot and no message. The demo uses Thai, Malay, Chinese and English. The product accepts reports in other languages too. Bug Rojak connects feedback to the code fix and brings the update back to the player.

## End-to-End Loop & 3 Human Gates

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

People resolve uncertain merges, approve or reject the diff, and decide when to send replies.

## Explicit Safety Boundaries & Non-Goals

- Player text is untrusted input. Every Discord message passes a rule-based gate before any agent reads it. Noise, repeats, floods and messages that try to instruct the AI are held back, and a person can release any of them. Attachments are never read.
- The agent that edits code never reads a player's own words. It gets the issue title as fenced data and the listed files, may change only those files on its own branch, and a person approves the diff.
- Card numbers and email addresses are removed before a message is stored or sent to the agent.

Money-related issues are locked to P0 and routed to an engineer. Codex fixes run on branches in a local copy. The original directory stays untouched. If source lookup finds no match, code work stops there. Bug Rojak works alongside existing ticketing systems. Large production repositories and additional intake channels are next.

## Quick Start & Live Demo Walkthrough

On Windows with Python 3.12, create `.venv` and install `requirements.txt` into it. Configure `DISCORD_BOT_TOKEN` and `DISCORD_CHANNELS` for live intake. Double-click `start.bat` to open the app.

1. Select Sky Island and connect Discord.
2. Choose the agent and connect the game's code.
3. Click **Import**, then **Run all** to read, group and grade the reports.
4. Review uncertain merges and open the P0 engineer hand-off.
5. Open the startup black-screen issue. Click **Find in code**, then **Look ahead**.
6. Run the Codex fix, review and approve the diff, then review and send replies.
7. Post another startup black-screen report in a different language on Discord. Click **Import**. It joins the existing issue and keeps its progress.

## Built with Codex

- Four teammates developed in parallel with separate Codex chats and shared specs.
- We used Codex to review PRs before merging them.
- The product uses Codex to locate source and produce a reviewable branch fix.

## Where This Goes

Nothing in the loop is specific to games. A workspace is a channel where users write and a repository where the code lives. The same steps apply to a mobile app with store reviews, a SaaS product with a support inbox, or firmware with field reports: read every report in its own language, group them into issues, grade them, find the line, look ahead for the same mistake, let Codex propose the fix, let a person approve it, and tell each user in their own language. Today the product ships with two demo games and Discord; the channel and the repository are the only parts that change.

Today it reads Discord and fixes games. The same loop works anywhere users report problems in their own words: app stores, support inboxes, community chats. Next: more channels, and a look-ahead that learns each team's past bugs.
