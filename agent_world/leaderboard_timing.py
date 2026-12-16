"""Sequential timing evidence shared by the standalone dashboard and the lab."""
import json
import math
from pathlib import Path

METHOD = "sequential-replay-v1"
TIMING_CHECK_RECIPES = frozenset({"participant-v9"})


def successful_seconds(raw: bytes, run_id: str, model: str) -> list[float]:
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get("schema_version") != 1 or data.get("method") != METHOD:
        raise ValueError("Unrecognized timing check")
    if data.get("run_id") != run_id or data.get("model") != model:
        raise ValueError("Timing check belongs to a different run or model")
    rows = data.get("decisions")
    if not isinstance(rows, list) or len(rows) != data.get("calls"):
        raise ValueError("Incomplete timing check")
    seconds = []
    for row in rows:
        if not isinstance(row, dict) or "failure_kind" not in row:
            raise ValueError("Missing timing outcome")
        if row["failure_kind"] is None:
            value = row.get("seconds")
            if type(value) not in (int, float) or not 0 <= value < math.inf:
                raise ValueError("Invalid decision time")
            seconds.append(value)
    if not seconds or len(seconds) != data.get("successful_calls"):
        raise ValueError("Inconsistent successful decision count")
    return seconds


def checked_mean_seconds(root: Path, run_id: str, model: str) -> float:
    raw = (Path(root) / "runs/jobs" / run_id / "timing-probe.json").read_bytes()
    seconds = successful_seconds(raw, run_id, model)
    return sum(seconds) / len(seconds)
