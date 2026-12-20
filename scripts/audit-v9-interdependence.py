"""Analyze completed v9 worlds only. No model calls or simulation changes."""
import json
import runpy
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
audit = runpy.run_path(str(ROOT / "scripts/audit-v9-communities.py"))
WORK = {"gather", "chop", "mine", "harvest", "fish"}
MATERIALS = ("food", "water", "fiber", "wood", "stone")


def census(events):
    counts = Counter(worlds=1)
    work = defaultdict(Counter)
    production = defaultdict(Counter)
    receipts = defaultdict(list)
    shipments = defaultdict(list)
    chains = []
    spot_receipts = defaultdict(set)
    onward = set()
    alive = set()
    first_bonus = {}
    later = set()
    public_asks = defaultdict(set)
    possible = set()
    # Union over recorded views gives the public order book seen by anyone per tick.
    for e in events:
        if e["type"] == "agent_observation":
            for offer in e["data"]["observation"].get("open_trades", []):
                if offer["public"] and offer["receive"].get("coin"):
                    public_asks[e["tick"]].add(offer["from_agent"])
    saw_ask = set()
    saw_other_ask = set()
    harvesters = Counter()
    farm_sites = defaultdict(set)
    harvests = []
    for event in events:
        kind, actor, tick, data = (event[k] for k in ("type", "actor_id", "tick", "data"))
        if kind == "agent_spawned":
            alive.add(actor)
        elif kind == "death":
            alive.remove(actor)
        elif kind == "agent_observation" and actor in receipts:
            later.add(actor)
            if any(seller not in {actor, source} for seller in public_asks[tick]
                   for _, source in receipts[actor]):
                possible.add(actor)
            for offer in data["observation"].get("open_trades", []):
                if offer["from_agent"] != actor and offer["receive"].get("coin"):
                    saw_ask.add(actor)
                    if any(source != offer["from_agent"] for _, source in receipts[actor]):
                        saw_other_ask.add(actor)
        elif kind in WORK:
            resource = data["resource"]
            work[actor][resource] += 1
            production[actor][resource] += data["quantity"]
            counts["extractions"] += 1
            counts[kind] += 1
            if kind == "gather":
                if data["skill_yield_bonus"] == 2:
                    first_bonus.setdefault(actor, tick)
            if kind == "harvest":
                harvesters[actor] += 1
                site = tuple(sorted(data["source_position"].items()))
                harvests.append((actor, site, set(farm_sites[site])))
        elif kind == "farm":
            farm_sites[tuple(sorted(event["position"].items()))].add(actor)
        elif kind == "craft":
            counts["crafted_" + data["recipe"]] += 1
        elif kind == "offer_trade":
            offer = data["trade"]
            counts["offers"] += 1
            for side in ("give", "receive"):
                if offer[side].get("coin"):
                    counts["coin_" + side] += 1

        if kind in {"accept_trade", "contract_settled"}:
            tx = data["transaction"]
            seller, buyer = tx["seller_id"], tx["buyer_id"]
            flows = [(seller, buyer, tx["give"]), (buyer, seller, tx["receive"])]
            counts[kind] += 1
        elif kind == "gift":
            flows = [(actor, data["to"], data["items"])]
        else:
            continue
        for sender, recipient, bundle in flows:
            for item, amount in bundle.items():
                if amount <= 0:
                    continue
                if kind == "accept_trade" and tx["give"] and tx["receive"]:
                    if any(t < tick and other != recipient for t, other in spot_receipts[sender, item]):
                        onward.add(item)
                    spot_receipts[recipient, item].add((tick, sender))
                shipments[sender, item].append((tick, recipient, amount))
                if item != "coin":
                    continue
                counts["coin_" + kind] += 1
                if kind == "gift":
                    counts["coin_kind_" + data["kind"]] += 1
                for prior, source in receipts[sender]:
                    if prior < tick and source != recipient:
                        chains.append([prior, source, sender, tick, recipient])
                receipts[recipient].append((tick, sender))

    counts["later_public_third_party_any_distance"] = len(possible)
    counts["recipients_observed_later"] = len(later)
    counts["later_saw_coin_ask"] = len(saw_ask)
    counts["later_saw_third_party_coin_ask"] = len(saw_other_ask)
    for item in onward:
        counts["spot_chain_worlds_" + item] += 1
    counts["survivors"] = len(alive)
    counts["worlds_coin_spot"] = int(counts["coin_accept_trade"] > 0)
    counts["worlds_coin_chain"] = int(bool(chains))
    counts["worlds_coin_flow"] = int(bool(receipts))
    counts["different_recipients"] = len(receipts)
    for agent in alive:
        counts["max_bonus_by_20"] += first_bonus.get(agent, 80) < 20
        counts["all_five"] += all(work[agent][r] for r in MATERIALS)
        counts["four_plus"] += sum(bool(work[agent][r]) for r in MATERIALS) >= 4
        for resource in MATERIALS:
            counts["ever_" + resource] += work[agent][resource] > 0
    for actor, site, prior in harvests:
        if prior and actor not in prior:
            counts["other_farm_harvest"] += 1
    # Screen for repeat supply, not proof of provenance or voluntary specialization.
    suppliers = []
    for (actor, item), deliveries in shipments.items():
        if item not in MATERIALS:
            continue
        if len({t // 40 for t, _, _ in deliveries}) < 2:
            continue
        counts["repeat_pairs"] += 1
        if len({buyer for _, buyer, _ in deliveries}) < 2:
            continue
        if production[actor][item] < sum(q for _, _, q in deliveries):
            continue
        suppliers.append([actor, item, deliveries])
    counts["suppliers"] = len(suppliers)
    counts["worlds_with_supplier"] = int(bool(suppliers))
    return dict(counts=counts, harvesters=harvesters, chains=chains, suppliers=suppliers)


def main():
    db = sqlite3.connect((ROOT / "data/model-benchmarks.sqlite").as_uri() + "?mode=ro", uri=True)
    digest, = db.execute("SELECT value FROM database_metadata WHERE key='catalog_sha256'").fetchone()
    catalog = json.loads(audit["checked"](audit["CATALOG"], digest))
    totals = Counter()
    for model in catalog["models"]:
        if model.get("suite") != "participant-v9":
            continue
        runs = [r for r in model["runs"] if r.get("included_in_model_result", True)]
        if sorted(r["seed"] for r in runs) != [11, 41, 73]:
            continue
        for run in runs:
            events, _ = audit["load_world"](db, run, "ready")
            row = census(events)
            totals.update(row["counts"])
            print(json.dumps(dict(report=run["report_path"], **row), sort_keys=True))
    print(json.dumps(dict(total=totals), sort_keys=True))


if __name__ == "__main__":
    main()
