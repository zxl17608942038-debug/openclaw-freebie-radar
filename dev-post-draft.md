<!-- DEV draft — DO NOT PUBLISH until owner confirms DEV account.
Tags: #openclawchallenge + workshopwonders (add via DEV tag field)
Cover image + demo video link to be inserted before publishing. -->

*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

## What it does

Freebies expire fast: free API credits, VPS restocks, cashback windows, limited-time software giveaways. Checking five forums by hand every half hour is exactly the kind of recurring chore an agent should own.

**Freebie Radar Agent** patrols public sources (V2EX deals/free nodes, OpenRouter's free-model list, Xianbao deal search) every 30 minutes, classifies each find into five categories — AI/API credits, VPS/domain/cloud, phone/data/cashback, virtual perks/coupons, software freebies/codes — dedupes against a persistent ledger so nothing is ever pushed twice, flags time-limited items for immediate push, and writes a grouped daily report at 08:00. Zero cost, read-only, no logins, no purchases.

## How it works

OpenClaw is the orchestrator, not a code-writing wrapper:

- **Skill** — `skills/freebie-radar/SKILL.md` is the playbook OpenClaw discovers in the workspace: when to patrol, how to judge urgency, when to stay silent, and the zero-cost rules (no card binding, no deposits, back off on 403/429, never bypass captchas).
- **Tool use** — the agent runs `radar_tool.py scan|daily` through its exec tool. The script only fetches and classifies; the agent reads the JSON and decides what gets pushed, what goes in the report, and what gets logged.
- **State** — `output/state.json` + `output/items.jsonl` form the dedup ledger the agent maintains across runs, alongside run/push journals. That cross-run memory is why this lives in OpenClaw instead of a cron'd script.
- **Scheduling** — OpenClaw cron drives the 30-minute patrol and the 08:00 daily report; a `HEARTBEAT.md` checklist catches a missed patrol and surfaces unacknowledged urgent items.

Real runs on 2026-12-21 (OpenClaw 2026.12.16, free model endpoint, zero cost): the first patrol found 8 new items across 3 categories with all three sources healthy and tracked 18 free OpenRouter models; a later agent patrol added 2 more (ledger 8 -> 10 items); the next agent patrol returned `new_count=0, urgent=0, source_status={'V2EX': 'ok(5)', 'OpenRouter': 'ok(0)', 'Xianbao': 'ok(7)'}` — dedup working, agent stayed silent except its run-log line. Session logs are in `output/agent-*.log`.

## Demo

<!-- Insert ≤2-minute demo video: onboard → "run a freebie-radar patrol" →
     agent calls the tool → urgent push + ledger update → daily report. -->
Demo video (60s): `demo.mp4` in the repo root — upload to DEV/YouTube and paste the embed link here before publishing.

## Track

**Workshop Wonders** — this is operations automation: a research/monitoring workflow that used to eat manual checking time now runs itself, with an audit trail (run log, push log, dedup ledger) a human can inspect.

## Setup

Public repo: https://github.com/zxl17608942038-debug/openclaw-freebie-radar . `npm install -g openclaw@latest`, `openclaw onboard` with any model (local/free works), point the workspace at the repo, and ask the agent to run a patrol. No paid services required.

## Disclosure

The five-category taxonomy and source list adapt my pre-existing personal freebie radar; the OpenClaw skill, agent workflow, ledger handling, and repository were built new for this challenge. AI assistance was used for writing. No private data, credentials, or paid services are involved.
