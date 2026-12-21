# Demo video script (≤2 min) — record after OpenClaw run approval
Blocker today: OpenClaw package installed (2026.12.16 via bun) but executing
third-party code needs owner's explicit go-ahead; no video faked.

1. (0:00) Terminal: `openclaw --version` + workspace tree (skills/freebie-radar).
2. (0:15) `openclaw onboard` already done; open agent session, prompt:
   "Run a freebie-radar patrol."
3. (0:35) Show agent loading SKILL.md, exec-calling radar_tool.py scan,
   JSON returning (new_count, source_status).
4. (1:00) Agent writes run-log line; show output/state.json ledger + items.jsonl
   (dedup keys); re-run patrol → new_count 0, agent stays silent. ← the wow beat
5. (1:30) Prompt: "Generate today's freebie report." Show output/daily-*.md
   grouped by 5 categories.
6. (1:50) Show cron list (30m patrol / 08:00 report) + HEARTBEAT.md. End card:
   repo link + #openclawchallenge.
Commands checklist: openclaw --version · openclaw cron list · cat output/run-log.md
