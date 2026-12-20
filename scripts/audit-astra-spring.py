"""Reconcile the December 19 spring continuations using local evidence only."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "runs"
PARENT = "gpt-6-3-astra-v9-20261219"
COMMIT = "cfc6fbead957f63d1450c5d66aad2a025c62e368"
STORE = "structure-16"


def read(path):
    return json.loads(path.read_bytes())


def require(ok, label):
    if not ok:
        raise ValueError(label)


def audit(condition, parent, digest):
    name = f"astra-spring-{condition}-20261219"
    folder = ROOT / "managed" / name / "seed-41"
    job = read(ROOT / "jobs" / name / "job.json")
    manifest = read(folder / "run-manifest.json")
    report = read(folder / "run-report.json")
    receipt = read(folder / "run-checkpoint.commit.json")
    for artifact, key in (("run.jsonl", "event"), ("run-snapshot.json", "snapshot"),
                          ("run-checkpoint.pkl", "checkpoint")):
        require(sha256((folder / artifact).read_bytes()).hexdigest() == receipt[key + "_sha256"], artifact)
    state = read(folder / "run-snapshot.json")
    require(job["launch_commit"] == manifest["provenance"]["git_sha"] == COMMIT, name)
    require(manifest["branch_origin"] == dict(parent=PARENT, condition=condition, tick=80,
                                               seed=41, checkpoint_sha256=digest), name)
    require(manifest["status"] == "completed" and report["run"]["completed"]
            and state["tick"] == manifest["final_tick"] == manifest["target_ticks"] == 120, name)
    require(report["reliability"]["benchmark_integrity_status"] == "clean"
            and report["usage"]["attempts_without_usage"] == 0, name)
    events = [json.loads(line) for line in (folder / "run.jsonl").read_bytes().splitlines()]
    require(len(events) == receipt["event_count"], name)
    usage = [json.loads(line) for line in (folder / "run-usage.jsonl").read_bytes().splitlines()]
    expected = Counter((a, t) for a in parent["agents"] for t in range(80, 120))
    require(Counter((u["agent_id"], u["tick"]) for u in usage) == expected, name)
    for kind in ("agent_observation", "agent_response"):
        require(Counter((e["actor_id"], e["tick"]) for e in events if e["type"] == kind) == expected, kind)
    stock = Counter(parent["structures"][STORE]["inventory"])
    low = stock["food"]
    flows, totals, kinds = Counter(), Counter(), Counter()
    prompts, choices = {}, {}
    for e in events:
        k, a, t, d = (e[key] for key in ("type", "actor_id", "tick", "data"))
        kinds[k] += 1
        if k == "agent_prompt" and t == 80:
            prompts[a] = d
        if k == "agent_response" and t == 80:
            choices[a] = d["actions"]
        if k in {"store", "retrieve"} and d["structure_id"] == STORE:
            item = d["item"]
            stock[item] += d["quantity"] * (1 if k == "store" else -1)
            flows[f"{a} {k} {item}"] += d["quantity"]
            low = min(low, stock["food"])
        if k in {"gather", "harvest", "fish"} and d["resource"] == "food":
            totals["food extracted"] += d["quantity"]
            if a == "agent-6":
                totals["6 farm" if d.get("improved_land") else "6 wild"] += d["quantity"]
        if a == "agent-6" and k == "move":
            totals["6 moves"] += 1
        if k == "gift":
            totals[d["kind"] + " units"] += sum(d["items"].values())
    require(stock == Counter(state["structures"][STORE]["inventory"]), "warehouse balance")
    require(len(prompts) == 10, name)
    print(name, "warehouse minimum food", low, "closing", stock, flows)
    print(totals, kinds)
    print("health changes", {a: x["health"] - parent["agents"][a]["health"] for a, x in state["agents"].items()})
    print("model evidence", Counter((u["model"], u["response_model"], u["model_provenance"]) for u in usage))
    return manifest, prompts, choices


def main():
    folder = ROOT / "managed" / PARENT / "seed-41"
    parent = read(folder / "run-snapshot.json")
    digest = sha256((folder / "run-checkpoint.pkl").read_bytes()).hexdigest()
    ordinary, p, a = audit("ordinary", parent, digest)
    loss, q, b = audit("crop-loss", parent, digest)
    for key in ("population", "config", "turn_resolution", "recipe_fingerprint_sha256"):
        require(ordinary[key] == loss[key], key)
    print("Different opening prompts", sorted(i for i in p if p[i] != q[i]))
    print("Same opening prompt but different actions", sorted(i for i in p if p[i] == q[i] and a[i] != b[i]))


if __name__ == "__main__":
    main()
