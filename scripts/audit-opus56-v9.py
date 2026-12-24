"""Reproduce the Opus 5.6 v9 exchange comparison from local completed ledgers."""
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent_world.capability_reanalysis import policies, rescore

STUDY = "claude-opus-5-6-v9-20261222"
PEERS = ["GPT-6.3 Astra", "Fable 5.2", "GPT-6.1 Sol", "GPT-6.2 Sol", "Opus 5.5"]


def census(path):
    counts = Counter()
    offers, fills, attempts = {}, Counter(), set()
    traders = set()
    for line in path.with_name("run.jsonl").open():
        e = json.loads(line)
        k, d = e["type"], e["data"]
        counts[k] += 1
        if k == "offer_trade":
            trade = d["trade"]
            offers[trade["id"]] = trade["lots_total"]
            counts["public"] += trade["public"]
        elif k == "accept_trade":
            trade = d["trade"]
            key = trade["id"]
            fills[key] += 1
            attempts.add(key)
            traders.update([e["actor_id"], trade["from_agent"]])
            counts["coin_deals"] += "coin" in trade["give"] or "coin" in trade["receive"]
            counts["lag_" + str(e["tick"] - trade["created_tick"])] += 1
        elif k in ("invalid_action", "contention_failure") and d.get("action", {}).get("type") == "accept_trade":
            attempts.add(d["action"].get("trade_id"))
            counts["failed_accept"] += 1
            counts[e["message"]] += 1
        elif k in ("invalid_action", "contention_failure") and d.get("action", {}).get("type") in ("offer_trade", "gift"):
            counts["failed_" + d["action"]["type"]] += 1
        elif k == "gift":
            counts["label_" + d["kind"]] += 1
        elif k == "build" and len(d["structure"]["contributors"]) > 1:
            counts["joint"] += 1
    assert counts["run_completed"] == 1 and counts["run_phase_timing"] == 80
    assert len(offers) == counts["offer_trade"] and all(n <= offers[i] for i, n in fills.items())
    counts.update(attempted_ids=len(attempts.intersection(offers)), filled_ids=len(fills),
                  full=sum(n == offers[i] for i, n in fills.items()), traders=len(traders),
                  offered_lots=sum(offers.values()))
    return counts


def main():
    ready = json.loads((ROOT / "runs/jobs" / STUDY / "job.json").read_text())["analysis_readiness"]
    assert ready["status"] == "ready" and ready["integrity"] == "clean" and not ready["blockers"]
    assert ready["usage_coverage_pct"] == 100 and ready["transfer_accounting"]["complete"]
    db = sqlite3.connect(f"file:{ROOT / 'data/model-benchmarks.sqlite'}?mode=ro", uri=True)
    groups = {"Opus 5.6": ready["reports"]}
    for label in PEERS:
        groups[label] = [r[0] for r in db.execute("""
            SELECT r.source_report FROM runs r JOIN run_cohorts rc USING(run_id)
            JOIN models m ON m.model_key=rc.model JOIN benchmark_trials bt USING(run_id)
            WHERE m.suite='participant-v9' AND m.label=? AND bt.included_in_model_result=1
            ORDER BY r.seed""", (label,))]
    for label, paths in groups.items():
        result = rescore(ROOT, paths, policies(ROOT)["participant-v9"])
        print(label, result["capability"]["score"])
        total = Counter()
        for p, cell in zip(paths, result["cells"]):
            counts = census(ROOT / p)
            total.update(counts)
            if label == "Opus 5.6":
                print(cell["seed"], cell["capability"]["score"], dict(counts), cell["events_sha256"])
        print({k: total[k] for k in ("offer_trade", "attempted_ids", "filled_ids", "full",
              "offered_lots", "accept_trade", "failed_accept", "coin_deals", "label_payment",
              "label_barter", "label_gift", "joint", "traders", "public", "contract_proposed")})


if __name__ == "__main__":
    main()
