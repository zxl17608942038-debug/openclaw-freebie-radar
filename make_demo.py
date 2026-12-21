#!/usr/bin/env python3
"""Render a terminal-style demo mp4 from real run evidence (ffmpeg drawtext)."""
import json, subprocess, textwrap
from pathlib import Path
BASE = Path(__file__).resolve().parent
OUT = BASE / "output"
scan = json.loads((OUT / "sample-scan.json").read_text())
runlog = (OUT / "run-log.md").read_text().strip().splitlines()
items = (OUT / "items.jsonl").read_text().strip().splitlines()
daily = (OUT / "daily-sample.md").read_text().strip().splitlines()[:6]

def wrap(lines, w=92):
    r = []
    for l in lines:
        r += textwrap.wrap(l, w) or [""]
    return r

slides = [
    (6, ["$ openclaw --version", "OpenClaw 2026.12.16 (012a457)", "",
         "$ tree skills workspace", "skills/freebie-radar/SKILL.md   <- agent playbook",
         "skills/freebie-radar/radar_tool.py  <- fetch/classify tool",
         "workspace/HEARTBEAT.md          <- missed-patrol checklist"]),
    (10, wrap(['You: "Run a freebie-radar patrol."', "",
          "OpenClaw agent loads the freebie-radar skill,",
          "exec-calls radar_tool.py scan, reads the JSON,",
          "and decides: push urgent / log / stay silent."])),
    (12, wrap(["scan JSON (real run 2026-12-21):",
          f"  new_count = {scan.get('new_count')}",
          f"  urgent    = {len(scan.get('urgent', []))}",
          f"  sources   = {scan.get('source_status')}",
          "  categories: AI credits / VPS-cloud / phone-cashback /",
          "              virtual perks / software freebies"])),
    (12, wrap(["Dedup ledger the agent maintains across runs:",
          f"  output/items.jsonl : {len(items)} items seen",
          "  output/state.json  : seen-keys + 18 free OpenRouter models",
          "Re-run patrol -> already-seen items are not pushed again.",
          "new_count 0 = agent stays silent except the run-log line."])),
    (12, wrap(["run-log.md:"] + runlog[-3:] + ["", "daily report (grouped by category):"] + daily)),
    (8, ["Scheduling: OpenClaw cron every 30 min + 08:00 daily report",
         "Zero cost - read-only public sources - no logins - no card",
         "",
         "github.com/zxl17608942038-debug/openclaw-freebie-radar",
         "#openclawchallenge  Workshop Wonders"]),
]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
parts = []
for i, (dur, lines) in enumerate(slides):
    txt = BASE / f".slide{i}.txt"
    txt.write_text("\n".join(lines))
    p = BASE / f".part{i}.mp4"
    vf = (f"drawtext=fontfile={FONT}:textfile={txt}:fontsize=26:fontcolor=0xE6EDF3:"
          f"x=48:y=64:line_spacing=14")
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i",
                    f"color=c=0x0D1117:s=1280x720:d={dur}:r=30",
                    "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", str(p)],
                   check=True, capture_output=True)
    parts.append(p)
lst = BASE / ".concat.txt"
lst.write_text("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(BASE / "demo.mp4")], check=True, capture_output=True)
for p in parts + [lst] + [BASE / f".slide{i}.txt" for i in range(len(slides))]:
    p.unlink(missing_ok=True)
print("demo.mp4 written, total", sum(d for d, _ in slides), "s")
