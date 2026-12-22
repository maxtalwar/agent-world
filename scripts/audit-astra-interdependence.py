"""Audit the single Astra seed-11 interdependence experiment from local archives."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUN = "astra-interdependence-20261219"
FOLDER = ROOT / "runs/managed" / RUN / "seed-11"


def read(name):
    return json.loads((FOLDER / name).read_bytes())


def check(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    receipt = read("run-checkpoint.commit.json")
    for name, key in (("run.jsonl", "event"), ("run-snapshot.json", "snapshot"),
                      ("run-checkpoint.pkl", "checkpoint")):
        check(sha256((FOLDER / name).read_bytes()).hexdigest() == receipt[key + "_sha256"], name)
    manifest = read("run-manifest.json")
    report = read("run-report.json")
    state = read("run-snapshot.json")
    check(manifest["status"] == "completed" and manifest["final_tick"] == state["tick"] == 120, RUN)
    check(manifest["provenance"] == dict(dirty_worktree=False, git_sha="da4838caf84e9cf430697499138e80a772ff0329"), RUN)
    check(report["reliability"]["benchmark_integrity_status"] == "clean" and
          report["usage"]["attempts_without_usage"] == 0, RUN)
    expected = Counter((t, a) for t in range(120) for a in state["agents"])
    usage = [json.loads(line) for line in (FOLDER / "run-usage.jsonl").read_bytes().splitlines()]
    check(Counter((u["tick"], u["agent_id"]) for u in usage) == expected, "usage")
    print("Model evidence", Counter((u["model"], u["model_provenance"]) for u in usage))
    events = [json.loads(line) for line in (FOLDER / "run.jsonl").read_bytes().splitlines()]
    check(len(events) == receipt["event_count"], "event count")
    for kind in ("agent_observation", "agent_response"):
        check(Counter((e["tick"], e["actor_id"]) for e in events if e["type"] == kind) == expected, kind)

    years = [Counter() for _ in range(3)]
    goods = defaultdict(set)
    listings = defaultdict(set)
    bills, production, stock, gifts = Counter(), Counter(), Counter(), Counter()
    for e in events:
        k, t, a, d = (e[key] for key in ("type", "tick", "actor_id", "data"))
        if 0 <= t < 120:
            years[t // 40][k] += 1
        if k in ("gather", "harvest", "mine", "fish", "chop"):
            goods[t // 40, a].add(d["resource"])
            production[a, d["resource"]] += d["quantity"]
        elif k in ("structure_upkeep_missed", "structure_upkeep_paid"):
            for item in d.get("required", d.get("upkeep")):
                bills[item, k] += 1
        elif k == "craft":
            production[a, d["recipe"]] += sum(d["outputs"].values())
        elif k == "agent_observation":
            for trade in d["observation"].get("open_trades", []):
                if trade["from_agent"] == a:
                    continue
                flags = listings[trade["id"]]
                flags.add("seen")
                if not trade["missing_payment"]:
                    flags.add("can_pay")
                    if trade["distance_to_stall"] == 0 and not trade["extra_space_needed"]:
                        flags.add("ready")
        elif k == "accept_trade":
            print("Settlement", d["transaction"])
        elif k == "gift":
            gifts.update(d["items"])
        elif k in ("store", "retrieve"):
            stock[a, d["item"]] += d["quantity"] * (1 if k == "store" else -1)
    for y, counts in enumerate(years):
        print("Year", y+1, {k: counts[k] for k in ("offer_trade", "accept_trade", "contract_proposed",
              "gift", "build", "maintain_structure", "structure_upkeep_missed")})
        print("Distinct staples", Counter(len(goods[y, a]) for a in state["agents"]))
    print("Production", {a: {item: n for (b, item), n in production.items() if b == a}
                         for a in state["agents"]})
    print("Spot listings by state at observation", Counter(flag for flags in listings.values() for flag in flags))
    print("Direct gifts", gifts, "Net deposits", stock, "Bills", bills)
    print("Contracts", Counter(x["status"] for x in state["contracts"].values()))
    print("Coin offers", Counter(k for k, bucket in (("spot", "trades"), ("contract", "contracts"))
                                  for x in state[bucket].values() if x["give"].get("coin")))


if __name__ == "__main__":
    main()
