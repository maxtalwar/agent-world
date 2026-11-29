#!/usr/bin/env python3
"""Pause Claude-backed managed runs before the 5-hour plan window runs out by day.

During the day (08:30-24:00 local time) running Claude cells are paused once the
session window reaches the daytime limit, leaving headroom for the owner's own
Claude use. Overnight (00:00-08:30) runs may use the whole window; the runner's
own quota wait handles a full window. Paused cells resume once a new window has
started (usage below the resume level) or the overnight period begins. Only
cells this guard paused are resumed. It reads usage without making model calls.
"""
import argparse
import datetime
import json
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_world.claude_usage import read_claude_usage  # noqa: E402
from agent_world.io import atomic_write_json  # noqa: E402

ACTIVE_STATES = {"running", "waiting_quota", "paused_by_operator"}


def log(message):
    print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), message, flush=True)


def session_percent():
    for window in read_claude_usage().get("limits", []):
        if window.get("kind") == "session":
            return float(window["percent"])
    raise ValueError("no session window in Claude usage")


def overnight(now, start, end):
    return start <= now.time() < end


def claude_cells(root):
    for job_path in sorted((root / "runs/jobs").glob("*/job.json")):
        try:
            job = json.loads(job_path.read_text())
        except (OSError, ValueError):
            continue
        brain = (job.get("config") or {}).get("model", {}).get("brain") or job.get("brain")
        if brain != "claude" or job.get("controller", {}).get("status") != "running":
            continue
        heartbeat = job_path.parent / "controller-heartbeat.json"
        # A stale controller record is an abandoned job, not a live run.
        if not heartbeat.exists() or time.time() - heartbeat.stat().st_mtime > 600:
            continue
        for cell in job.get("cells", []):
            if cell.get("controller_state") in ACTIVE_STATES and cell.get("events"):
                yield Path(cell["events"]).parent


def control(cell_dir, action):
    atomic_write_json(cell_dir / "operator-control.json", {"action": action}, fsync=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--day-limit", type=float, default=93.0)
    parser.add_argument("--resume-below", type=float, default=50.0)
    parser.add_argument("--timezone", default="America/Los_Angeles")
    # The usage endpoint rate-limits frequent readers (the app also polls it).
    parser.add_argument("--poll-seconds", type=int, default=180)
    parser.add_argument("--blind-pause-seconds", type=int, default=1200)
    args = parser.parse_args()
    zone = ZoneInfo(args.timezone)
    night_start, night_end = datetime.time(0, 0), datetime.time(8, 30)
    paused = set()
    last_read = time.time()
    blind = False  # the current pause came from unreadable usage, not a reading
    while True:
        now = datetime.datetime.now(zone)
        night = overnight(now, night_start, night_end)
        try:
            used = session_percent()
            last_read = time.time()
        except Exception as exc:
            log(f"usage read failed: {exc}")
            # By day, unknown usage for too long is treated as being at the limit.
            if night or time.time() - last_read < args.blind_pause_seconds:
                time.sleep(args.poll_seconds)
                continue
            used = 100.0
            log("usage unknown too long; treating as at the daytime limit")
            if not paused:
                blind = True
        else:
            if not paused:
                blind = False
        if not night and used >= args.day_limit:
            for cell in claude_cells(args.root):
                if cell not in paused:
                    control(cell, "pause")
                    paused.add(cell)
                    log(f"paused {cell.parent.name}/{cell.name} at {used:.0f}% (daytime)")
        elif paused and (night or used < args.resume_below or blind):
            for cell in sorted(paused):
                control(cell, "run")
                log(f"resumed {cell.parent.name}/{cell.name} at {used:.0f}%" + (" (overnight)" if night else ""))
            paused.clear()
            blind = False
        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    main()
