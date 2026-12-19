"""Batch the standalone dashboard's ledger reads in the current lab checkout."""
import json
import logging
from pathlib import Path
import subprocess
import sys


def _measure(report):
    from agent_world.run_report import load_usage_attempts, partial_usage_paths
    from agent_world.usage import summarize_usd_cost, summarize_decision_latency

    protocol = json.loads(report.read_text())["benchmarks"]["protocol"]
    outcome = protocol.get("scoring_policy") == "outcome-production"
    usage = report.with_name("run-usage.jsonl")
    partials = partial_usage_paths(usage) if outcome else []
    attempts = load_usage_attempts(usage, partials, strict=True)
    cost = summarize_usd_cost(attempts)
    timing = None
    if outcome:
        committed = [row for row in attempts if row.get("committed", True)]
        timing = summarize_decision_latency(committed, attempts)
    return (cost["cost_usd"]["total"] if cost and cost["available"] else None, timing)


def _stamp(path):
    stat = path.stat()
    return path.name, stat.st_mtime_ns, stat.st_size


class UsageCache:
    """Reprice only changed ledgers, with a single interpreter for the batch."""

    def __init__(self, root):
        self.root = root
        self.entries = {}

    def get(self, report):
        return self.entries.get(report, (None, (None, None)))[1]

    def refresh(self, reports):
        package = self.root / "agent_world"
        sources = sorted(package.glob("*pricing.py")) + [package / "usage.py", package / "run_report.py"]
        try:
            version = tuple(map(_stamp, sources))
        except OSError:
            self.entries.clear()
            return
        pending = {}
        for path in reports:
            try:
                stamp = (version, _stamp(path), _stamp(path.with_name("run-usage.jsonl")),
                         tuple(map(_stamp, sorted(path.parent.glob("run-usage-partial-tick-*.jsonl")))))
            except OSError:
                self.entries.pop(path, None)
                continue
            if self.entries.get(path, (None,))[0] != stamp:
                self.entries.pop(path, None)
                pending[path] = stamp
        if not pending:
            return
        try:
            result = subprocess.run([sys.executable, "-m", "agent_world.leaderboard_pricing"],
                                    input=json.dumps(list(map(str, pending))), cwd=self.root,
                                    capture_output=True, text=True, check=True, timeout=60)
            for path, value in zip(pending, json.loads(result.stdout), strict=True):
                self.entries[path] = pending[path], value
        except (OSError, ValueError, subprocess.SubprocessError):
            logging.getLogger(__name__).warning("Ledger refresh failed, falling back to reported usage", exc_info=True)


if __name__ == "__main__":
    results = []
    for name in json.load(sys.stdin):
        try:
            results.append(_measure(Path(name)))
        except (OSError, ValueError, KeyError, TypeError):
            results.append((None, None))
    print(json.dumps(results))
