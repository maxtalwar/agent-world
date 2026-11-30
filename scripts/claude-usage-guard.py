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
import subprocess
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


PROBE_DIR = Path.home() / ".cache/agent-world/claude-usage-probe"


def probe_percent():
    """Five-hour utilization reported by a minimal Claude CLI call.

    Every Claude response carries a rate_limit_event with the plan's window
    utilization. The usage endpoint rate-limits frequent readers, so this is the
    primary reading; its cost is a two-token Haiku reply.
    """
    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["claude", "-p", "--model", "claude-haiku-5-5", "--output-format", "stream-json", "--verbose",
         "--strict-mcp-config", "--tools", "", "--setting-sources", "", "--no-session-persistence", "Reply ok"],
        cwd=PROBE_DIR, capture_output=True, text=True, timeout=120)
    for line in result.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "rate_limit_event":
            info = event.get("rate_limit_info") or {}
            window = (info.get("unifiedWindows") or {}).get("five_hour") or {}
            if "utilization" in window:
                return 100.0 * float(window["utilization"])
            if info.get("rateLimitType") == "five_hour" and info.get("status") == "rejected":
                return 100.0
    raise ValueError("no five-hour utilization in Claude CLI output")


def endpoint_percent():
    for window in read_claude_usage().get("limits", []):
        if window.get("kind") == "session":
            return float(window["percent"])
    raise ValueError("no session window in Claude usage")


def session_percent():
    try:
        return probe_percent()
    except Exception as exc:  # fall back to the usage endpoint
        log(f"CLI usage probe failed: {exc}")
        return endpoint_percent()


def projected(readings, used, lead_seconds):
    """Usage expected by the time a pause takes effect, from the recent burn rate."""
    recent = [r for r in readings if r[0] >= readings[-1][0] - 600] if readings else []
    if len(recent) < 2 or recent[-1][0] <= recent[0][0]:
        return used
    rate = max(0.0, (recent[-1][1] - recent[0][1]) / (recent[-1][0] - recent[0][0]))
    return used + rate * lead_seconds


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
    parser.add_argument("--poll-seconds", type=int, default=60)
    parser.add_argument("--idle-poll-seconds", type=int, default=300)
    # A pause takes effect once in-flight decisions finish; leave room for that.
    parser.add_argument("--pause-lead-seconds", type=int, default=180)
    parser.add_argument("--blind-pause-seconds", type=int, default=1200)
    parser.add_argument("--daytime-until", type=datetime.datetime.fromisoformat, default=None,
                        help="Apply the daytime limit overnight too until this time (owner needs Claude).")
    args = parser.parse_args()
    zone = ZoneInfo(args.timezone)
    night_start, night_end = datetime.time(0, 0), datetime.time(8, 30)
    paused = set()
    last_read = time.time()
    blind = False  # the current pause came from unreadable usage, not a reading
    readings = []  # (time, percent) since the last window reset
    while True:
        now = datetime.datetime.now(zone)
        night = overnight(now, night_start, night_end)
        if args.daytime_until and now < args.daytime_until.astimezone(zone):
            night = False
        try:
            used = session_percent()
            last_read = time.time()
            readings = [r for r in readings if r[1] <= used] + [(last_read, used)]
            if len(readings) > 30:
                readings = readings[-30:]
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
        expected = projected(readings, used, args.pause_lead_seconds)
        if not night and expected >= args.day_limit:
            for cell in claude_cells(args.root):
                if cell not in paused:
                    control(cell, "pause")
                    paused.add(cell)
                    log(f"paused {cell.parent.name}/{cell.name} at {used:.0f}% (projected {expected:.0f}%, daytime)")
        elif paused and (night or used < args.resume_below or blind):
            for cell in sorted(paused):
                control(cell, "run")
                log(f"resumed {cell.parent.name}/{cell.name} at {used:.0f}%" + (" (overnight)" if night else ""))
            paused.clear()
            blind = False
        active = paused or any(True for _ in claude_cells(args.root))
        time.sleep(args.poll_seconds if active else args.idle_poll_seconds)


if __name__ == "__main__":
    main()
