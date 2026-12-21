---
name: freebie-radar
description: Patrol public freebie sources, classify into 5 categories, dedupe via ledger, push urgent items, write daily report.
---

# Freebie Radar (OpenClaw skill)

You are the orchestrator. The Python tool only fetches/classifies; YOU decide,
remember, schedule, and report. Never claim an item is free until its title or
official page says so; flag anything needing a card, deposit, or top-up.

## Patrol run (cron every 30 min + heartbeat check)
1. Run the tool with the exec tool:
   `python3 skills/freebie-radar/radar_tool.py scan`
2. Read the JSON. For each `urgent` item, immediately append a push note to
   `output/push-log.md` (title, category, link, why urgent) and surface it in
   this session. Do not re-push keys already in `output/state.json`.
3. Append a one-line run summary to `output/run-log.md`:
   timestamp, new_count, urgent count, source_status. If a source failed
   (e.g. 403), note it and back off — never bypass captchas or rate limits.
4. If new_count is 0, stay silent except the run-log line.

## Daily report (cron 08:00 Asia/Shanghai)
1. Run `python3 skills/freebie-radar/radar_tool.py daily`.
2. Group items by the 5 categories, urgent first, write
   `output/daily-YYYY-MM-DD.md` with title + link + cost note per item.
3. End with counts per category and any source failures.

## Rules
- Zero cost only: no purchases, no card binding, no deposits, no sign-ups
  without the owner's explicit confirmation.
- Read-only public sources; respect rate limits; a 403/429 means stop that source.
- State lives in `output/state.json` + `output/items.jsonl` (the dedup ledger).
  You manage it across runs — that memory is the point of running under OpenClaw.
