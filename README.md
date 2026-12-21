# Freebie Radar Agent

An OpenClaw agent that patrols public freebie sources every 30 minutes,
classifies finds into 5 categories (AI/API credits · VPS/domain/cloud ·
phone/data/cashback · virtual perks/coupons · software freebies/codes),
dedupes against a persistent ledger, pushes time-limited items immediately,
and writes a daily report at 08:00. Zero cost, read-only, no logins.

## Where OpenClaw does the work
- **Skill**: `skills/freebie-radar/SKILL.md` — the agent's playbook. OpenClaw
  discovers it in the workspace and loads it on demand.
- **Tool use**: the agent runs `radar_tool.py scan|daily` via its exec tool,
  reads the JSON, and decides what is urgent, what to push, what to stay
  silent about. The Python script only fetches and classifies.
- **State/memory**: `output/state.json` + `output/items.jsonl` are the dedup
  ledger the agent maintains across runs; `output/run-log.md` and
  `output/push-log.md` are its run/push journals.
- **Scheduling**: OpenClaw cron (30-min patrol, 08:00 daily report) plus a
  heartbeat checklist in `workspace/HEARTBEAT.md` that catches missed patrols.

## Run it
```bash
npm install -g openclaw@latest        # Node 24+
openclaw onboard                       # pick any model, incl. local/free
# point the agent workspace at this repo, then ask:
#   "Run a freebie-radar patrol"  /  "Generate today's freebie report"
# cron: every 30m -> patrol; 08:00 Asia/Shanghai -> daily report
python3 skills/freebie-radar/radar_tool.py scan    # tool alone (what the agent calls)
```

## Sample output (real run, 2026-12-21)
`output/sample-scan.json`: 8 new items, 0 urgent, sources
V2EX ok(5) / OpenRouter ok(0, 18 free models tracked) / Xianbao ok(5).
`output/daily-sample.md` is the grouped daily report from that run.
Later agent patrols (2026-12-21): ledger grew 8 -> 10 items, then a patrol
returned new_count=0 / urgent=0 with all sources ok (dedup silence);
see `output/run-log.md` and `output/agent-freelm1.log`.
Demo: `demo.mp4` (60s, rendered from the real run evidence).

## Disclosure
Built for the OpenClaw Challenge Round 2 (Workshop Wonders). The category
taxonomy and source list adapt the author's pre-existing personal freebie
radar; the OpenClaw skill, agent workflow, ledger handling, and this repo are
new for the challenge. No paid services; any model works, including local.
