"""Time a benchmarked model's decisions one at a time, with nothing else in flight.

Benchmarks collect each tick's decisions in parallel, and some providers slow
every call as more run at once, so a run's own elapsed times depend on how many
workers it used. This probe replays real prompts recorded by the run, exactly as
they were sent, sequentially against the same connector and model, and records
the elapsed time of each decision. The result is comparable across models and
independent of benchmark parallelism. It never changes run evidence or scores.

    python3 -m agent_world.timing_probe RUN_ID [--calls 30]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import time
from dataclasses import fields
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_world.brain_factory import BrainSpec, create_brains
from agent_world.brain_runtime import BrainRuntime
from agent_world.env import load_dotenv
from agent_world.interface import PreparedObservation, build_observation, build_static_context
from agent_world.io import atomic_write_json
from agent_world.models import WorldConfig
from agent_world.protocols import get_recipe
from agent_world.world import WorldEngine

METHOD = "sequential-replay-v1"
# Boards whose time per decision comes from this check; finalization starts it
# automatically for their benchmarks, and the dashboard waits for it.
TIMING_CHECK_RECIPES = {"participant-v9"}
RETRY_SECONDS = 1800.0


def _events(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def recorded_prompts(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each recorded decision prompt: tick, agent, dynamic payload, and hashes."""
    observations = {}
    prompts = []
    for event in events:
        data = event.get("data") or {}
        key = (event.get("tick"), event.get("actor_id"))
        if event.get("type") == "agent_observation" and data.get("format") == "compact_dynamic_v2":
            observations[key] = data["observation"]
        elif event.get("type") == "agent_prompt" and key in observations:
            prompts.append({"tick": key[0], "agent_id": key[1], "observation": observations.pop(key),
                            "dynamic_sha256": data.get("dynamic_sha256"),
                            "static_context_sha256": data.get("static_context_sha256")})
    return prompts


def evenly_spaced(items: list[Any], count: int) -> list[Any]:
    if count >= len(items):
        return list(items)
    step = len(items) / count
    return [items[int(index * step)] for index in range(count)]


def prepared_observation(engine: WorldEngine, prompt: dict[str, Any]) -> PreparedObservation:
    """A connector input whose static and dynamic prompt match the recorded one."""
    observation = PreparedObservation(build_observation(engine.state, prompt["agent_id"]))
    observation.dynamic_json = json.dumps(prompt["observation"], separators=(",", ":"), sort_keys=True)
    static = build_static_context(observation.get("world", {}))
    if hashlib.sha256(static.encode()).hexdigest() != prompt["static_context_sha256"]:
        raise ValueError("Rebuilt rulebook does not match the recorded prompt")
    if hashlib.sha256(observation.dynamic_json.encode()).hexdigest() != prompt["dynamic_sha256"]:
        raise ValueError("Rebuilt observation does not match the recorded prompt")
    return observation


def probe(run_id: str, *, root: Path, calls: int = 30, check_only: bool = False) -> dict[str, Any]:
    job = json.loads((root / "runs/jobs" / run_id / "job.json").read_text())
    model = job["config"]["model"]
    recipe = get_recipe(job.get("protocol") or job.get("recipe"))
    defaults = recipe.defaults()
    cells = [c for c in job["cells"] if Path(c["events"]).exists()]
    per_cell = max(1, -(-calls // len(cells)))
    samples = []
    for cell in cells:
        snapshot = json.loads(Path(cell["snapshot"]).read_text())
        names = {f.name for f in fields(WorldConfig)}
        config = WorldConfig(**{k: v for k, v in snapshot["config"].items() if k in names})
        engine = WorldEngine.create(config, agent_names=[f"Agent {i + 1}" for i in range(defaults["agents"])])
        for prompt in evenly_spaced(recorded_prompts(_events(Path(cell["events"]))), per_cell):
            samples.append((cell["seed"], prompt, prepared_observation(engine, prompt), engine))
    samples = evenly_spaced(samples, calls)
    if check_only:
        return {"run_id": run_id, "verified_prompts": len(samples),
                "seeds": sorted({seed for seed, *_ in samples})}
    spec = BrainSpec(type=model["brain"], model=model["id"],
                     reasoning_effort=model.get("reasoning_effort") or recipe.reasoning_effort,
                     connector_profile=defaults["connector_profile"],
                     conversation_mode=defaults["conversation_mode"],
                     session_max_turns=defaults["session_max_turns"])
    results = []
    brain = None
    for seed, prompt, observation, engine in samples:
        if brain is None:
            brain = next(iter(create_brains(engine, spec, BrainRuntime()).values()))
            preflight = getattr(brain, "preflight", None)
            error = preflight() if callable(preflight) else None
            if error:
                raise RuntimeError(f"Connector preflight failed: {error}")
        started = time.monotonic()
        decision = brain.decide(observation)
        elapsed = time.monotonic() - started
        results.append({"seed": seed, "tick": prompt["tick"], "agent_id": prompt["agent_id"],
                        "seconds": round(elapsed, 3), "failure_kind": getattr(decision, "failure_kind", None)})
    ok = [r["seconds"] for r in results if not r["failure_kind"]]
    if not ok:
        raise RuntimeError("Every probe decision failed")
    summary = {
        "schema_version": 1, "run_id": run_id, "method": METHOD, "model": model["id"],
        "reasoning_effort": spec.reasoning_effort, "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "calls": len(results), "successful_calls": len(ok),
        "mean_seconds": round(statistics.mean(ok), 2), "median_seconds": round(statistics.median(ok), 2),
        "decisions": results,
    }
    atomic_write_json(root / "runs/jobs" / run_id / "timing-probe.json", summary, fsync=True)
    return summary


def probe_until_done(run_id: str, *, root: Path, calls: int = 30, retry_hours: float = 24.0,
                     sleep=time.sleep) -> dict[str, Any] | None:
    """Run the check, retrying (for example after a plan usage limit) until it succeeds."""
    deadline = time.monotonic() + retry_hours * 3600
    while True:
        if (root / "runs/jobs" / run_id / "timing-probe.json").exists():
            return None
        try:
            return probe(run_id, root=root, calls=calls)
        except (RuntimeError, OSError) as exc:
            if time.monotonic() + RETRY_SECONDS > deadline:
                raise
            print(f"timing check failed ({exc}); retrying in {RETRY_SECONDS / 60:.0f} minutes", flush=True)
            sleep(RETRY_SECONDS)


def start_after_finalization(job: dict[str, Any], root: Path, *, popen=None) -> bool:
    """Start a detached timing check for a finished benchmark on a timed board."""
    recipe = job.get("recipe") or job.get("protocol")
    if job.get("kind") != "benchmark" or recipe not in TIMING_CHECK_RECIPES:
        return False
    if (root / "runs/jobs" / job["run_id"] / "timing-probe.json").exists():
        return False
    import subprocess
    import sys
    log = open(root / "runs/jobs" / job["run_id"] / "timing-probe.log", "a", encoding="utf-8")
    (popen or subprocess.Popen)(
        [sys.executable, "-m", "agent_world.timing_probe", job["run_id"], "--root", str(root), "--retry-hours", "24"],
        cwd=str(Path(__file__).resolve().parents[1]), stdout=log, stderr=log, stdin=subprocess.DEVNULL,
        start_new_session=True)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run_id")
    parser.add_argument("--calls", type=int, default=30)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--check", action="store_true", help="Verify recorded prompts rebuild exactly; make no calls.")
    parser.add_argument("--retry-hours", type=float, default=0.0,
                        help="Keep retrying a failed check (e.g. after a usage limit) for this long.")
    args = parser.parse_args()
    root = args.root.resolve()
    # API connectors (OpenRouter) read their key from the checkout's .env, as runs do.
    load_dotenv(root / ".env")
    if args.retry_hours and not args.check:
        result = probe_until_done(args.run_id, root=root, calls=args.calls, retry_hours=args.retry_hours)
        if result is None:
            print("timing check already recorded")
            return
    else:
        result = probe(args.run_id, root=root, calls=args.calls, check_only=args.check)
    print(json.dumps({k: v for k, v in result.items() if k != "decisions"}, indent=2))


if __name__ == "__main__":
    main()
