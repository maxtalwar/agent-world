#!/usr/bin/env python3
"""Pause every live Codex-backed managed run before it reaches the plan limit or spends credits.

The owner's rule: Codex runs use the plan's 5-hour and weekly windows only, never
credits. When a window runs out Codex silently falls back to credits, so the
runner itself keeps going; this guard is the stop. It watches every managed job
whose model runs on Codex (no per-run setup), pauses its live cells when the
5-hour window is about to reach the limit, the weekly window is full, a limit is
reported reached, or the credit balance drops, and resumes only the cells it
paused once both windows have room again. It reads limits without model calls.
"""
import argparse
import datetime
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_world.codex_brain import _rate_limit_buckets, _read_plan_usage_from_app_server  # noqa: E402
from agent_world.io import atomic_write_json  # noqa: E402

ACTIVE_STATES = {"running", "waiting_quota", "paused_by_operator"}
REQUESTS = [
    {"id": 1, "method": "initialize", "params": {
        "clientInfo": {"name": "agent-world", "version": "0.1"}, "capabilities": {"experimentalApi": True}}},
    {"id": 2, "method": "account/rateLimits/read", "params": None},
]


def log(message):
    print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), message, flush=True)


def read_limits():
    """(five-hour percent, weekly percent, limit reached?, credit balance or None)."""
    buckets = _rate_limit_buckets(_read_plan_usage_from_app_server(shutil.which("codex"), REQUESTS, 30))
    bucket = buckets.get("codex") or next(iter(buckets.values()))
    balance = (bucket.get("credits") or {}).get("balance")
    return (float(bucket["primary"]["usedPercent"]), float((bucket.get("secondary") or {}).get("usedPercent", 0)),
            bool(bucket.get("rateLimitReachedType")), None if balance is None else float(balance))


def codex_cells(root):
    for job_path in sorted((root / "runs/jobs").glob("*/job.json")):
        try:
            job = json.loads(job_path.read_text())
        except (OSError, ValueError):
            continue
        brain = (job.get("config") or {}).get("model", {}).get("brain") or job.get("brain")
        if brain != "codex" or job.get("controller", {}).get("status") != "running":
            continue
        heartbeat = job_path.parent / "controller-heartbeat.json"
        # A stale controller record is an abandoned job, not a live run.
        if not heartbeat.exists() or time.time() - heartbeat.stat().st_mtime > 600:
            continue
        for cell in job.get("cells", []):
            if cell.get("controller_state") in ACTIVE_STATES and cell.get("events"):
                yield Path(cell["events"]).parent


def projected(readings, used, lead_seconds):
    """Five-hour usage expected by the time a pause takes effect, from the recent burn rate."""
    recent = [r for r in readings if r[0] >= readings[-1][0] - 600] if readings else []
    if len(recent) < 2 or recent[-1][0] <= recent[0][0]:
        return used
    rate = max(0.0, (recent[-1][1] - recent[0][1]) / (recent[-1][0] - recent[0][0]))
    return used + rate * lead_seconds


def decide(*, five_hour, weekly, reached, balance, last_balance, expected, args):
    """Why live cells must stop now, or None."""
    if reached:
        return "a plan limit is reached"
    if weekly >= args.weekly_limit:
        return f"weekly window at {weekly:.0f}%"
    if expected >= args.limit:
        return f"5-hour window at {five_hour:.0f}% (projected {expected:.0f}%)"
    if balance is not None and last_balance is not None and balance < last_balance - 0.001:
        return f"credits dropped {last_balance:.2f} -> {balance:.2f}"
    return None


def control(cell_dir, action):
    atomic_write_json(cell_dir / "operator-control.json", {"action": action}, fsync=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--limit", type=float, default=93.0)
    parser.add_argument("--weekly-limit", type=float, default=99.0)
    parser.add_argument("--resume-below", type=float, default=50.0)
    # A Sol benchmark can use 90% of a 5-hour window in five minutes.
    parser.add_argument("--poll-seconds", type=int, default=30)
    parser.add_argument("--idle-poll-seconds", type=int, default=300)
    parser.add_argument("--pause-lead-seconds", type=int, default=90)
    args = parser.parse_args()
    paused, readings, last_balance = set(), [], None
    while True:
        cells = set(codex_cells(args.root))
        try:
            five_hour, weekly, reached, balance = read_limits()
        except Exception as exc:
            log(f"limit read failed: {exc}")
            # Unknown limits with live cells: stop them rather than risk credits.
            for cell in sorted(cells - paused):
                control(cell, "pause")
                paused.add(cell)
                log(f"paused {cell.parent.name}/{cell.name} (limits unreadable)")
            time.sleep(args.poll_seconds)
            continue
        now = time.time()
        readings = [r for r in readings if r[1] <= five_hour] + [(now, five_hour)]
        readings = readings[-40:]
        running = cells - paused
        reason = decide(five_hour=five_hour, weekly=weekly, reached=reached, balance=balance,
                        last_balance=last_balance if running else None,
                        expected=projected(readings, five_hour, args.pause_lead_seconds), args=args)
        if reason:
            for cell in sorted(running):
                control(cell, "pause")
                paused.add(cell)
                log(f"paused {cell.parent.name}/{cell.name}: {reason}")
        elif paused and not reached and five_hour < args.resume_below and weekly < args.weekly_limit:
            for cell in sorted(paused):
                if cell.exists():
                    control(cell, "run")
                    log(f"resumed {cell.parent.name}/{cell.name} at {five_hour:.0f}% (weekly {weekly:.0f}%)")
            paused.clear()
        last_balance = balance
        time.sleep(args.poll_seconds if (cells or paused) else args.idle_poll_seconds)


if __name__ == "__main__":
    main()
