"""Recorded provenance reviews and owner decisions applied to derived views, never original reports."""
import copy
import hashlib
import json
from pathlib import Path


def accepted_report(root, path, report):
    catalog = Path(root) / "data/run-sources.json"
    if not catalog.exists():
        return report
    relative = str(Path(path).resolve().relative_to(Path(root).resolve()))
    decisions = json.loads(catalog.read_text()).get("benchmark_acceptances", [])
    entry = next((e for e in decisions if e["report_path"] == relative), None)
    if entry is None:
        return report
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != entry["report_sha256"]:
        raise ValueError("Provenance acceptance does not match current report bytes")
    if entry.get("review_type") == "infrastructure_compatibility":
        for artifact, digest in (("review_path", "review_sha256"), ("recovery_path", "recovery_sha256")):
            if hashlib.sha256((Path(root) / entry[artifact]).read_bytes()).hexdigest() != entry[digest]:
                raise ValueError("Provenance review artifact changed")
        recovery = json.loads((Path(root) / entry["recovery_path"]).read_text())
        if recovery.get("resampling_deviation"):
            raise ValueError("Infrastructure review cannot waive resampled decisions")
    benchmark = report["benchmarks"]
    protocol, trial = benchmark["protocol"], benchmark["trial"]
    cohorts = list(benchmark["cohorts"].values())
    if (protocol["id"] != entry["recipe"] or protocol.get("recipe_fingerprint_sha256") != entry["recipe_sha256"]
            or trial["seed"] != entry["seed"] or not report["run"]["completed"]
            or any(c["model"] != entry["model"] for c in cohorts)):
        raise ValueError("Provenance acceptance identity mismatch")
    if any(set(c.get("quality_flags", [])) - {"benchmark_code_fingerprint_mismatch"} for c in [trial, *cohorts]):
        raise ValueError("Provenance acceptance does not waive other integrity failures")
    result = copy.deepcopy(report)
    result["provenance_acceptance"] = entry
    if not entry.get("review_type"):
        result["owner_acceptance"] = entry
    for c in [result["benchmarks"]["trial"], *result["benchmarks"]["cohorts"].values()]:
        c["original_quality_flags"] = c.get("quality_flags", [])
        c["quality_flags"] = []
        c["protocol_compliant"] = True
    result["benchmarks"]["trial"]["certification"] = "eligible_replication"
    return result


def single_seed_admission(root, paths):
    """An exact, hash-bound owner exception; never waives trial integrity.

    Covers a single seed or, when every listed report has its own entry, an
    owner-approved subset of the required seeds. A subset returns a combined
    record whose "seeds" lists the admitted seeds.
    """
    root = Path(root).resolve()
    if not paths:
        return None
    catalog = root / "data/run-sources.json"
    if not catalog.exists():
        return None
    admissions = json.loads(catalog.read_text()).get("single_seed_admissions", [])
    entries = []
    for value in paths:
        entry = _report_admission(root, value, admissions)
        if entry is None:
            return None
        entries.append(entry)
    if len(entries) == 1:
        return entries[0]
    if len({e["model"] for e in entries}) != 1 or len({e["seed"] for e in entries}) != len(entries):
        return None  # A subset admission covers distinct seeds of one model.
    reasons = list(dict.fromkeys(e.get("reason", "") for e in entries if e.get("reason")))
    return {"seeds": sorted(e["seed"] for e in entries), "model": entries[0]["model"],
            "recipe": entries[0]["recipe"], "reason": "; ".join(reasons), "entries": entries}


def _report_admission(root, value, admissions):
    path = Path(value)
    path = path.resolve() if path.is_absolute() else (root / path).resolve()
    relative = str(path.relative_to(root))
    entry = next((e for e in admissions if e["report_path"] == relative), None)
    if entry is None:
        return None
    report = json.loads(path.read_text())
    trial = report["benchmarks"]["trial"]
    protocol = report["benchmarks"]["protocol"]
    if (hashlib.sha256(path.read_bytes()).hexdigest() != entry["report_sha256"]
            or not report["run"]["completed"] or not trial["protocol_compliant"]
            or trial.get("quality_flags") or trial["seed"] != entry["seed"]
            or protocol["id"] != entry["recipe"]
            or protocol["recipe_fingerprint_sha256"] != entry["recipe_sha256"]
            or any(c["model"] != entry["model"] or not c["protocol_compliant"] or c.get("quality_flags")
                   for c in report["benchmarks"]["cohorts"].values())):
        raise ValueError("Single-seed admission does not match clean completed evidence")
    return entry
