#!/usr/bin/env python3
"""Read-only social history of the Dec 19 v9 catalog. No scoring or model calls."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data/run-sources.json"
FOCUS = "gpt-6-3-astra-v9-20261219"
CHANNELS = ("create_group", "publish_rule", "record_agreement", "set_access_fee",
            "grant_access", "revoke_access", "offer_trade", "accept_trade",
            "contract_proposed", "contract_accepted", "contract_settled", "contract_defaulted")


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Changed evidence at {path}")
    return raw


def load_world(db, run, status):
    path = ROOT / run["report_path"]
    folder = path.parent
    hashes = db.execute("""
        SELECT report_sha256, usage_sha256, manifest_sha256 FROM runs
        JOIN benchmark_trials USING(run_id)
        WHERE source_report=? AND seed=? AND included_in_model_result=1
          AND certification='eligible_replication' AND protocol_compliant=1
    """, (run["report_path"], run["seed"])).fetchall()
    if len(hashes) != 1:
        raise ValueError(f"Unverified trial {path}")
    report_hash, usage_hash, manifest_hash = hashes[0]
    report = json.loads(checked(path, report_hash))
    checked(folder / "run-usage.jsonl", usage_hash)
    checked(folder / "run-manifest.json", manifest_hash)
    job = json.loads((ROOT / "runs/jobs" / folder.parent.name / "job.json").read_bytes())
    ready = job["analysis_readiness"]
    trial = report["benchmarks"]["trial"]
    if not (ready["status"] == status and ready["transfer_accounting"]["complete"]
            and ready["integrity"] == "clean" and ready["usage_coverage_pct"] == 100
            and run["report_path"] in ready["reports"] and trial["completed"]
            and trial["declared_protocol"] == "participant-v9" and trial["seed"] == run["seed"]):
        raise ValueError(f"Check admission for {path}")
    commit = json.loads((folder / "run-checkpoint.commit.json").read_bytes())
    snapshot = json.loads(checked(folder / "run-snapshot.json", commit["snapshot_sha256"]))
    events = [json.loads(line) for line in checked(folder / "run.jsonl", commit["event_sha256"]).splitlines()]
    if len(events) != commit["event_count"] or snapshot["tick"] != 80:
        raise ValueError(f"Unexpected horizon or event count in {folder}")
    return events, snapshot["structures"]


def census(events, structures):
    # A wait records benefit by type, so attribute only where the site is unique.
    sites = defaultdict(list)
    for sid, asset in structures.items():
        if asset["type"] == "shelter" and asset["status"] == "complete":
            sites[tuple(sorted(asset["position"].items()))].append(sid)
    grants, rests, stocks, upkeep = {}, defaultdict(list), Counter(), Counter()
    if any(not asset["owner_id"].startswith("agent-")
           for asset in structures.values()):
        raise ValueError("Review nonindividual ownership")
    totals = Counter()
    for e in events:
        k, a, t, data = e["type"], e["actor_id"], e["tick"], e["data"]
        if k in CHANNELS:
            totals[k] += 1
        if k == "agent_response":
            for action in data.get("actions") or []:
                if isinstance(action, dict) and action.get("type") in (*CHANNELS, "propose_contract"):
                    totals["requested_" + action["type"]] += 1
        if k == "grant_access":
            grants.setdefault((data["subject"], data["target"]), t)
        elif k == "revoke_access":
            grants.pop((data["subject"], data["target"]), None)
        elif k == "wait" and "shelter" in data["rest_structures"]:
            matches = sites[tuple(sorted(e["position"].items()))]
            if len(matches) != 1:
                raise ValueError("Ambiguous shelter location")
            sid = matches[0]
            rests[sid, a].append(t)
            totals["sheltered_waits"] += 1
            if a != structures[sid]["owner_id"]:
                totals["guest_waits"] += 1
        elif k in ("store", "retrieve"):
            stocks[data["structure_id"], a, k, data["item"]] += data["quantity"]
            if data["item"] == "food":
                totals[k + "_food"] += data["quantity"]
        elif k == "maintain_structure":
            upkeep[data["structure_id"], a] += 1
        elif k in ("invalid_action", "contention_failure") and data.get("action", {}).get("type") == "accept_trade":
            totals["accept_failed"] += 1
            if e["message"].startswith("Both parties must meet"):
                totals["accept_meeting"] += 1
            elif "carrying capacity" in e["message"]:
                totals["accept_capacity"] += 1
        elif k == "invalid_action" and e["message"].startswith("Only owners or contributors"):
            totals["maintenance_denied"] += 1
            if grants.get((data["action"]["structure_id"], a), 81) < t:
                totals["denied_after_prior_grant"] += 1
    details = {}
    for ids in sites.values():
        for sid in ids:
            asset = structures[sid]
            people = {a: ticks for (s, a), ticks in rests.items() if s == sid}
            totals["shelters"] += 1
            totals["shared_shelters"] += int(len(people) >= 2)
            cofunded = len(asset["contributors"]) >= 2
            totals["cofunded_shelters"] += int(cofunded)
            totals["shared_and_cofunded"] += int(cofunded and len(people) >= 2)
            for a, ticks in people.items():
                if a == asset["owner_id"]:
                    continue
                totals["guest_pairs"] += 1
                totals["guest_with_grant"] += int(grants.get((sid, a), 81) <= min(ticks))
                totals["repeat_guests"] += int(max(ticks) - min(ticks) >= 10)
                totals["guest_builders"] += int(a in asset["contributors"])
                totals["guest_maintainers"] += int(upkeep[sid, a] > 0)
            details[sid] = {a: [len(ts), min(ts), max(ts), upkeep[sid, a]]
                            for a, ts in people.items()}
    return totals, details, stocks


def main():
    db = sqlite3.connect((ROOT / "data/model-benchmarks.sqlite").as_uri() + "?mode=ro", uri=True)
    digest, = db.execute("SELECT value FROM database_metadata WHERE key='catalog_sha256'").fetchone()
    catalog = json.loads(checked(CATALOG, digest))
    summary = defaultdict(Counter)
    for model in catalog["models"]:
        if model.get("suite") != "participant-v9":
            continue
        runs = [r for r in model["runs"] if r.get("included_in_model_result", True)]
        seeds = sorted(r["seed"] for r in runs)
        if seeds not in ([11, 41, 73], [11, 41]):
            raise ValueError(f"Review seed policy for {model['label']}")
        status = "ready" if seeds == [11, 41, 73] else "provisional_ready"
        for run in runs:
            totals, details, stocks = census(*load_world(db, run, status))
            row = dict(study=Path(run["report_path"]).parent.parent.name,
                       seed=run["seed"], status=status, counts=dict(totals))
            if row["study"] == FOCUS:
                row["shelter_waits_first_last_upkeep"] = details
                row["storage_units"] = {" ".join(k): v for k, v in stocks.items()}
            for scope in ([status, FOCUS] if row["study"] == FOCUS else [status]):
                summary[scope]["worlds"] += 1
                summary[scope].update(totals)
                for metric in ("guest_pairs", "repeat_guests", "denied_after_prior_grant", "accept_trade"):
                    summary[scope]["worlds_with_" + metric] += int(totals[metric] > 0)
            print(json.dumps(row, sort_keys=True))
    print(json.dumps({"summary": summary}, sort_keys=True))


if __name__ == "__main__":
    main()
