"""Offline one-action stall counterfactuals on the verified v9 community sample."""
import copy
import json
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent_world.models import AgentDecision, Position, WorldConfig
from agent_world.world import WorldEngine

audit = runpy.run_path(str(ROOT / "scripts/audit-v9-communities.py"))


class Replay(WorldEngine):
    def _action_accept_trade(self, agent, action, ap):
        # Never feed a hypothetical purchase back into the historical trajectory.
        trial = copy.deepcopy(self, {id(self.state.events): list(self.state.events)})
        trial.state.config.local_stalls = True
        WorldEngine._action_accept_trade(trial, trial.state.agents[agent.id], action, ap)
        result = super()._action_accept_trade(agent, action, ap)
        event = self.state.events[-1]
        self.outcomes.append((event.tick, agent.id, event.type, event.message))
        reason = "accepted" if event.type == "accept_trade" else event.message
        if reason.startswith("Both parties"):
            trade = self.state.trades[action["trade_id"]]
            reason = "seller away" if agent.position == trade.escrow_position else "buyer away"
        self.counts[reason, trial.state.events[-1].type] += 1
        return result


def examine(events, snapshot):
    decisions = defaultdict(dict)
    expected = []
    offers = {}
    observations = defaultdict(list)
    seen, payable, onsite = set(), set(), set()
    for e in events:
        kind, tick, actor, data = e["type"], e["tick"], e["actor_id"], e["data"]
        if kind == "agent_response":
            decisions[tick][actor] = AgentDecision(**{
                k: data[k] for k in ("intent", "actions", "messages", "memory_updates", "failure_kind") if k in data
            })
        elif kind == "offer_trade":
            trade = data["trade"]
            offers[trade["id"]] = trade
        elif kind == "accept_trade" or (
            kind in {"invalid_action", "contention_failure"} and data["action"].get("type") == "accept_trade"
        ):
            expected.append((tick, actor, kind, e["message"]))
        elif kind == "agent_observation":
            obs = data["observation"]
            pos = Position(**obs["self"]["position"])
            inventory = Counter(obs["self"].get("inventory", {}))
            observations[tick].append((actor, pos, inventory))
            for trade in obs.get("open_trades", []):
                if actor == trade["from_agent"]:
                    continue
                key = trade["id"]
                seen.add(key)
                if inventory >= Counter(trade["receive"]):
                    payable.add(key)
                    if pos == Position(**trade["escrow_position"]):
                        onsite.add(key)

    counts = Counter(offers_total=len(offers), seen=len(seen), payable=len(payable), onsite=len(onsite))
    for key, trade in offers.items():
        if key in payable:
            continue
        # Only consider open ticks after posting and through the last actionable tick.
        if snapshot["trades"][key]["status"] not in ("expired", "open"):
            continue
        site = Position(**trade["escrow_position"])
        distances = [
            pos.distance_to(site)
            for tick in range(trade["created_tick"] + 1, min(trade["expires_tick"] + 1, 80))
            for actor, pos, bag in observations[tick]
            if actor != trade["from_agent"] and bag >= Counter(trade["receive"])
        ]
        audience = "public" if trade["public"] else "direct"
        counts[audience + "_unmatched_open_or_expired"] += 1
        for radius in (snapshot["config"]["visible_radius"], 8):
            if distances and min(distances) <= radius:
                counts[f"{audience}_if_public_radius_{radius}"] += 1

    engine = Replay.create(WorldConfig(**snapshot["config"]), [f"Agent {i+1}" for i in range(10)])
    engine.counts = Counter()
    engine.outcomes = []
    for tick in range(snapshot["tick"]):
        engine._resolve_tick(decisions[tick])
    if engine.outcomes != expected:
        raise ValueError("Historical acceptance outcomes diverged")
    actual = json.loads(json.dumps(engine.snapshot()))
    diff = [k for k in ("agents", "structures", "tiles", "trades", "market_history", "item_piles", "contracts")
            if actual[k] != snapshot[k]]
    return counts, engine.counts, diff


def main():
    db = sqlite3.connect((ROOT / "data/model-benchmarks.sqlite").as_uri() + "?mode=ro", uri=True)
    digest, = db.execute("SELECT value FROM database_metadata WHERE key='catalog_sha256'").fetchone()
    catalog = json.loads(audit["checked"](audit["CATALOG"], digest))
    totals, outcomes = Counter(), Counter()
    for model in catalog["models"]:
        runs = [r for r in model["runs"] if r.get("included_in_model_result", True)]
        if model.get("suite") != "participant-v9" or sorted(r["seed"] for r in runs) != [11, 41, 73]:
            continue
        for run in runs:
            events, _ = audit["load_world"](db, run, "ready")
            path = ROOT / run["report_path"]
            snapshot = json.loads(path.with_name("run-snapshot.json").read_bytes())
            counts, results, diff = examine(events, snapshot)
            if diff:
                print(model["label"], run["seed"], "final differences", diff, results)
            totals.update(counts)
            outcomes.update(results)
    print(totals)
    print(outcomes)


if __name__ == "__main__":
    main()
