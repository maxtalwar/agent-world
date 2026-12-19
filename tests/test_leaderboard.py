import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

from agent_world.leaderboard import LeaderboardStore, make_server, within, new_board, model_label


class LeaderboardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.store = LeaderboardStore(self.root)

    def test_explicit_recovery_stop_overrides_old_quota_heartbeat(self):
        job, path = self.fixture(complete=False)
        cell = job["cells"][0]
        Path(cell["run_manifest"]).write_text(json.dumps({"status": "paused_provider"}))
        cell.update(controller_state="needs_attention", controller_last_tick=27,
                    controller_attention="execution_payload_changed_evidence_decision",
                    controller_stop_reason="insufficient_quota")
        job["controller"] = {"status": "needs_attention"}
        path.with_name("controller-heartbeat.json").write_text(json.dumps({"cells": [{
            "id": "seed-11", "controller_state": "waiting_quota", "tick": 25,
            "attention": "quota_wait_budget_exhausted", "next_auto_resume_at_utc": "2026-09-11T00:00:00Z"}]}))
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["operational_state"], "needs_attention")
        self.assertEqual(run["cells"][0]["tick"], 27)
        self.assertIsNone(run["cells"][0]["retry_at"])

    def fixture(self, *, complete=True, digest="abc", recipe="participant-test"):
        output = self.root / "runs/managed/test/seed-11"
        output.mkdir(parents=True)
        report = {
            "run": {"completed": complete},
            "benchmarks": {"protocol": {"id": recipe, "recipe_fingerprint_sha256": digest}},
        }
        (output / "run-report.json").write_text(json.dumps(report))
        (output / "run-manifest.json").write_text(json.dumps({"status": "completed", "final_tick": 60}))
        job_dir = self.root / "runs/jobs/test"
        job_dir.mkdir(parents=True)
        job = {
            "run_id": "test", "kind": "benchmark", "recipe": "participant-test",
            "protocol": "participant-test", "recipe_fingerprint_sha256": "abc",
            "config": {"model": {"id": "gpt-test"}}, "launch_commit": "abc123",
            "cells": [{"id": "seed-11", "seed": 11, "output_dir": str(output),
                       "run_manifest": str(output / "run-manifest.json"), "target_ticks": 60}],
        }
        path = job_dir / "job.json"
        path.write_text(json.dumps(job))
        return job, path

    def test_bad_timing_evidence_keeps_the_run_visible_but_unranked(self):
        job, path = self.fixture(recipe="participant-v9")
        job.update(recipe="participant-v9", protocol="participant-v9")
        with patch.object(self.store, "aggregate", return_value={"results": [{"certified": True}]}):
            for content, message in [(None, "Awaiting"), ("{", "Cannot verify"), ("{}", "Cannot verify")]:
                if content is not None:
                    path.with_name("timing-probe.json").write_text(content)
                run, rows, _ = self.store.managed_run(job, path)
                self.assertEqual(rows, [])
                self.assertIn(message, " ".join(run["warnings"]))

    def test_quota_checkpoint_preserves_controller_state_and_event_timing(self):
        job, path = self.fixture(complete=False)
        cell = job["cells"][0]
        Path(cell["run_manifest"]).write_text('{"status":"paused_checkpoint"}')
        cell["events"] = str(Path(cell["output_dir"]) / "run.jsonl")
        Path(cell["events"]).write_text(json.dumps({"type": "run_quota_wait", "data": {
            "resume_at_unix": 1788739260, "provider_reset_at_utc": "2026-09-07T00:00:00Z"}}) + "\n")
        path.with_name("controller-heartbeat.json").write_text(json.dumps({"cells": [{
            "id": "seed-11", "state": "paused_checkpoint", "controller_state": "waiting_quota"}]}))
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["operational_state"], "waiting_quota")
        self.assertEqual(run["cells"][0]["retry_at"], "2026-09-07T00:01:00+00:00")
        self.assertEqual(run["cells"][0]["reset_at"], "2026-09-07T00:00:00Z")
        Path(cell["run_manifest"]).write_text('{"status":"completed"}')
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["operational_state"], "completed")
        self.assertIsNone(run["cells"][0]["retry_at"])

    def test_canonical_rankings_match_database_and_variant_is_labeled(self):
        root = Path(__file__).resolve().parents[1]
        boards = LeaderboardStore(root).canonical_boards()
        board = next(b for b in boards if b["recipe"] == "participant-v6")
        self.assertEqual(len(board["rows"]), 20)
        self.assertEqual(board["rows"][0]["model"], "Fable 5")
        self.assertEqual(board["rows"][0]["scores"]["sustained_competence"], 86.21)
        self.assertEqual(board["rows"][1]["model"], "Grok 4.6")
        self.assertEqual(board["rows"][1]["scores"]["sustained_competence"], 82.41)
        variant = next(r for r in board["rows"] if "Luna Max" in r["model"])
        self.assertEqual(variant["status"], "Controlled variant")
        self.assertEqual(variant["seeds"], [11, 41])
        spark = next(r for r in board["rows"] if "Spark" in r["model"])
        self.assertIsNone(spark["cost"])

    def test_report_fingerprint_routes_original_and_recovery_sources(self):
        # Exercise the actual subprocess protocol, with distinct frozen sources.
        sources = []
        for name, fingerprint in [("launch", "old"), ("recovery", "new")]:
            source = self.root / name
            package = source / "agent_world"
            package.mkdir(parents=True)
            (package / "__init__.py").write_text("")
            (package / "protocols.py").write_text(
                "from types import SimpleNamespace\n"
                "def get_recipe(recipe): return SimpleNamespace(id=recipe, digest='abc')\n")
            (package / "benchmarks.py").write_text(
                f"def benchmark_code_fingerprint(providers, recipe): return {fingerprint!r}\n"
                "def _report_providers(benchmark): return ['antigravity_cli']\n"
                f"def aggregate_benchmark_reports(reports, recipe): return {{'source': {name!r}, "
                "'rejected': reports[0].get('rejected', [])}\n")
            sources.append(source)
        job = {"run_id": "routing", "recipe": "participant-test",
               "recipe_fingerprint_sha256": "abc", "source_root": str(sources[0]),
               "execution_root": str(sources[1]), "cells": []}
        for fingerprint, expected in [("old", "launch"), ("new", "recovery")]:
            report = {"benchmarks": {"protocol": {"id": "participant-test",
                      "recipe_fingerprint_sha256": "abc", "code_fingerprint_sha256": fingerprint}}}
            result = self.store.aggregate(job, [report], (fingerprint,))
            self.assertEqual(result["source"], expected)
        # An actual rejection from a matching source is authoritative.
        report["rejected"] = [{"reason": "noncompliant"}]
        result = self.store.aggregate(job, [report], ("rejected",))
        self.assertEqual(result["rejected"], report["rejected"])
        report["benchmarks"]["protocol"]["code_fingerprint_sha256"] = "unrecognized"
        with self.assertRaises(ValueError):
            self.store.aggregate(job, [report], ("unknown",))
        # Removed execution worktrees must not lose a study: the recorded launch
        # commit is checked out on demand and used as the scoring source.
        pinned = self.root / ".local/leaderboard-scoring" / ("d" * 40)
        package = pinned / "agent_world"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("")
        (package / "protocols.py").write_text((sources[0] / "agent_world/protocols.py").read_text())
        (package / "benchmarks.py").write_text(
            (sources[0] / "agent_world/benchmarks.py").read_text().replace("'old'", "'unrecognized'").replace("'launch'", "'pinned'"))
        job = {**job, "launch_commit": "d" * 40, "cells": [{"worktree": str(self.root / "gone")}]}
        with patch("agent_world.leaderboard.pinned_package", return_value=pinned) as checkout:
            self.assertEqual(self.store.aggregate(job, [report], ("pinned",))["source"], "pinned")
        checkout.assert_called_once_with(self.root, "d" * 40)

    def test_unscorable_job_is_retried_later_not_every_refresh(self):
        (self.root / "agent_world").mkdir()
        (self.root / "agent_world/benchmarks.py").write_text("raise ValueError('incompatible')\n")
        job = {"run_id": "broken", "recipe": "participant-test", "cells": []}
        with patch("agent_world.leaderboard.subprocess.run", wraps=__import__("subprocess").run) as run:
            for _ in range(2):
                with self.assertRaisesRegex(ValueError, "unavailable or incompatible"):
                    self.store.aggregate(job, [{}], ("same",))
            self.assertEqual(run.call_count, 1)
            with patch("agent_world.leaderboard.time.monotonic", return_value=1e12), self.assertRaises(ValueError):
                self.store.aggregate(job, [{}], ("same",))
            self.assertEqual(run.call_count, 2)

    def test_recorded_commits_cover_recovery_sources(self):
        from agent_world.leaderboard import recorded_commits
        a, b, c = "a" * 40, "b" * 40, "c" * 40
        job = {"launch_commit": a, "orchestrator_commit": b,
               "execution_root": "/x/run-cohorts/job-recovery-controller-" + b[:12],
               "cells": [{"execution_commit": c, "worktree": "/x/job-seed-11-" + c[:12],
                          "historical_worktree": "/x/job-seed-11-" + a[:12]}]}
        self.assertEqual(recorded_commits(job), [a, b, c])

    def test_recovery_disclosure_does_not_become_variant_subtitle_on_catalog_fallback(self):
        root = Path(__file__).resolve().parents[1]
        board = next(b for b in LeaderboardStore(root).canonical_boards()
                     if b["recipe"] == "participant-v8-revised")
        gemini = next(r for r in board["rows"] if r["model"] == "Gemini 3.8 Flash")
        self.assertEqual(gemini["subtitle"], "")
        self.assertIn("CLI update", gemini["note"])

    def test_catalog_subset_status_uses_admitted_seed_count(self):
        boards = LeaderboardStore(Path(__file__).resolve().parents[1]).canonical_boards()
        board = next(b for b in boards if b["recipe"] == "participant-v9")
        row = next(r for r in board["rows"] if r["model"] == "Fable 5")
        self.assertEqual(row["seeds"], [11, 41])
        self.assertEqual(row["status"], "Provisional · 2 seeds")

    def test_opus_context_suffix_is_not_a_display_name(self):
        self.assertEqual(model_label("claude-opus-5[1m]"), "Opus 5")
        self.assertEqual(model_label("claude-opus-5[1M]"), "Opus 5")

    def test_partial_reports_never_reach_scorer(self):
        job, path = self.fixture(complete=False)
        with patch.object(self.store, "aggregate") as scorer:
            run, rows, result = self.store.managed_run(job, path)
        scorer.assert_not_called()
        self.assertFalse(rows)
        self.assertIsNone(result)

    def test_mismatched_recipe_and_digest_never_reach_scorer(self):
        for key, value in [("digest", "different"), ("recipe", "another-recipe")]:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as tmp:
                self.root = Path(tmp)
                self.store = LeaderboardStore(self.root)
                job, path = self.fixture(**{key: value})
                with patch.object(self.store, "aggregate") as scorer:
                    run, rows, result = self.store.managed_run(job, path)
                scorer.assert_not_called()
                self.assertFalse(rows)
                self.assertTrue(run["warnings"])

    def test_provisional_and_duplicate_replications_are_not_ranked(self):
        job, path = self.fixture()
        for status in ["provisional", "incomplete_replication"]:
            with self.subTest(status=status), patch.object(self.store, "aggregate", return_value={
                "results": [{"certified": False, "status": status}], "rejected": []}):
                run, rows, result = self.store.managed_run(job, path)
                self.assertFalse(rows)
                self.assertFalse(run["ranked"])

    def test_stale_running_heartbeat_is_not_presented_as_live(self):
        job, path = self.fixture(complete=False)
        manifest = Path(job["cells"][0]["run_manifest"])
        manifest.write_text('{"status":"running"}')
        path.with_name("controller-heartbeat.json").write_text(json.dumps({
            "checked_at_utc": "2000-01-01T00:00:00+00:00",
            "cells": [{"id": "seed-11", "state": "running", "tick": 12}],
        }))
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["state"], "status_stale")
        self.assertEqual(run["cells"][0]["tick"], 12)

    def test_controller_quota_state_wins_over_live_process_state(self):
        from datetime import datetime, timezone
        job, path = self.fixture(complete=False)
        Path(job["cells"][0]["run_manifest"]).write_text('{"status":"running"}')
        path.with_name("controller-heartbeat.json").write_text(json.dumps({
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "cells": [{"id": "seed-11", "state": "running", "controller_state": "waiting_quota", "tick": 53}],
        }))
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["state"], "waiting_quota")
        self.assertEqual(run["cells"][0]["tick"], 53)
        Path(job["cells"][0]["run_manifest"]).write_text('{"status":"completed","final_tick":60}')
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["state"], "completed")

    def test_restart_state_survives_a_paused_manifest(self):
        job, path = self.fixture(complete=False)
        cell = job["cells"][0]
        cell["controller_state"] = "restart_scheduled"
        Path(cell["run_manifest"]).write_text(json.dumps({"status": "paused_checkpoint"}))
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["operational_state"], "restart_scheduled")

    def test_terminal_manifest_wins_over_stale_heartbeat(self):
        job, path = self.fixture(complete=False)
        path.with_name("controller-heartbeat.json").write_text(json.dumps({
            "checked_at_utc": "2000-01-01T00:00:00+00:00",
            "cells": [{"id": "seed-11", "state": "running", "tick": 12}],
        }))
        run, _, _ = self.store.managed_run(job, path)
        self.assertEqual(run["cells"][0]["state"], "completed")
        self.assertEqual(run["cells"][0]["tick"], 60)

    def test_recipe_digests_remain_separate_boards(self):
        job, path = self.fixture(complete=False)
        job2 = {**job, "run_id": "test-other", "recipe_fingerprint_sha256": "different"}
        other = self.root / "runs/jobs/test-other"
        other.mkdir()
        (other / "job.json").write_text(json.dumps(job2))
        with patch.object(self.store, "canonical_boards", return_value=[]):
            payload = self.store.get()
        self.assertEqual(len(payload["boards"]), 1)
        primary = payload["boards"][0]
        self.assertEqual({b["id"] for b in [primary, *primary["study_groups"]]},
                         {"participant-test@abc", "participant-test@different"})

    def test_partial_managed_results_never_hide_catalog(self):
        self.fixture()
        catalog = new_board("participant-test")
        catalog["source"] = "Canonical metrics database"
        catalog["rows"] = [{"id": "old", "model": "Established", "rank": 1,
            "scores": {"sustained_competence": 80}, "evidence_paths": [str(self.root / "old-report.json")]}]
        run = {"id": "test", "model": "New", "ranked": True, "cells": []}
        row = {"id": "new", "model": "New", "scores": {"sustained_competence": 90},
               "report_paths": [str(self.root / "new-report.json")]}
        with patch.object(self.store, "canonical_boards", return_value=[catalog]), \
             patch.object(self.store, "managed_run", return_value=(run, [row], None)):
            payload = self.store.build()
        self.assertEqual(len(payload["boards"]), 1)
        board = payload["boards"][0]
        self.assertEqual(board["id"], "participant-test")
        self.assertEqual([r["model"] for r in board["rows"]], ["Established"])
        self.assertEqual(board["study_groups"][0]["rows"][0]["model"], "New")
        self.assertEqual(board["title"], "test")

    def test_reviewed_restoration_adds_new_model_without_hiding_catalog(self):
        self.fixture()
        (self.root / "data").mkdir(exist_ok=True)
        (self.root / "data/benchmark-release-compatibility.json").write_text(json.dumps({"participant-test": ["abc"]}))
        catalog = new_board("participant-test")
        catalog["source"] = "Canonical metrics database"
        catalog["rows"] = [{"id":"old", "model":"Established", "rank":1, "scores":{"sustained_competence":80}, "evidence_paths":[str(self.root/"old.json")]}]
        run = {"id":"test", "model":"New", "ranked":True, "cells":[]}
        row = {"id":"new", "model":"New", "scores":{"sustained_competence":90}, "report_paths":[str(self.root/"new.json")]}
        with patch.object(self.store, "canonical_boards", return_value=[catalog]), patch.object(self.store, "managed_run", return_value=(run,[row],None)):
            board = self.store.build()["boards"][0]
        self.assertEqual([r["model"] for r in board["rows"]], ["New", "Established"])
        self.assertEqual([r["rank"] for r in board["rows"]], [1, 2])
        self.assertEqual(board["study_groups"], [])

    def test_complete_managed_projection_can_replace_duplicate_catalog(self):
        self.fixture()
        evidence = str(self.root / "same-report.json")
        catalog = new_board("participant-test")
        catalog["source"] = "Canonical metrics database"
        catalog["rows"] = [{"id": "old", "model": "Same", "evidence_paths": [evidence]}]
        run = {"id": "test", "model": "Same", "ranked": True, "cells": []}
        row = {"id": "new", "model": "Same", "scores": {"sustained_competence": 80}, "report_paths": [evidence]}
        with patch.object(self.store, "canonical_boards", return_value=[catalog]), \
             patch.object(self.store, "managed_run", return_value=(run, [row], None)):
            payload = self.store.build()
        self.assertEqual(len(payload["boards"]), 1)
        self.assertEqual(payload["boards"][0]["id"], "participant-test@abc")
        self.assertEqual(payload["boards"][0]["study_groups"], [])

    def test_cache_refreshes_but_does_not_rebuild_per_request(self):
        with patch.object(self.store, "build", side_effect=[{"v": 1}, {"v": 2}]) as build:
            self.assertEqual(self.store.get(), {"v": 1})
            self.assertEqual(self.store.get(), {"v": 1})
            self.store.next_refresh = 0
            self.assertEqual(self.store.get(), {"v": 2})
            self.assertEqual(build.call_count, 2)

    def test_paths_cannot_escape_repository(self):
        with self.assertRaises(ValueError):
            within(self.root, "../private-file")
        link = self.root / "escape"
        link.symlink_to(self.root.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            within(self.root, "escape/private-file")

    def test_http_only_exposes_app_assets_and_read_only_api(self):
        server = make_server(self.root, port=0)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.shutdown)
        base = "http://127.0.0.1:" + str(server.server_port)
        for route in ["/", "/leaderboard.js", "/leaderboard.css", "/inter-latin.woff2", "/healthz"]:
            with urlopen(base + route) as response:
                self.assertEqual(response.status, 200)
                self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])
        for route in ["/.env", "/runs/jobs/test/job.json", "/../pyproject.toml"]:
            with self.assertRaises(HTTPError) as exc:
                urlopen(base + route)
            self.assertEqual(exc.exception.code, 404)
        with self.assertRaises(HTTPError) as exc:
            urlopen(base + "/api/leaderboards", data=b"{}")
        self.assertEqual(exc.exception.code, 404)


if __name__ == "__main__":
    unittest.main()


class DecisionTimingTests(unittest.TestCase):
    def test_pools_decisions_instead_of_seed_means(self):
        from agent_world.leaderboard import mean_decision_time
        reports=[{"usage":{"decision_latency":{"complete":True,"decision_seconds":v}}} for v in [[1,3,5],[11]]]
        self.assertEqual(mean_decision_time(reports),5)
        self.assertIsNone(mean_decision_time(reports+[{}]))

    def test_timing_check_uses_only_valid_samples_from_this_run(self):
        from agent_world.leaderboard import checked_mean_seconds
        with tempfile.TemporaryDirectory() as root:
            job = Path(root) / "runs/jobs/demo"
            job.mkdir(parents=True)
            sample = {"schema_version": 1, "method": "sequential-replay-v1", "model": "test",
                      "run_id": "demo", "calls": 3, "successful_calls": 2, "decisions": [
                          {"seconds": 2.0, "failure_kind": None}, {"seconds": 4.0, "failure_kind": None},
                          {"seconds": 90.0, "failure_kind": "timeout"}]}
            path = job / "timing-probe.json"
            path.write_text(json.dumps(sample))
            self.assertEqual(checked_mean_seconds(root, "demo", "test"), 3.0)
            for change in ({"run_id": "other"}, {"model": "other"}, {"method": "parallel"},
                           {"calls": 2}, {"successful_calls": 1}, {"decisions": []},
                           *({"decisions": [dict(seconds=v, failure_kind=None), *sample["decisions"][1:]]}
                             for v in (-1, True, None, float("nan"), float("inf")))):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    path.write_text(json.dumps({**sample, **change}))
                    checked_mean_seconds(root, "demo", "test")

    def test_standalone_dashboard_starts_without_the_checkout(self):
        import subprocess
        import sys
        source = Path(__file__).resolve().parents[1]
        installer = (source / "scripts/install-leaderboard.ps1").read_text()
        install = installer.split(" = @'", 1)[1].split("'@", 1)[0]
        with tempfile.TemporaryDirectory() as root:
            for name in ("agent_world", "scripts"):
                (Path(root) / name).symlink_to(source / name, target_is_directory=True)
            subprocess.run([sys.executable, "-c", install], cwd=root, check=True)
            app = Path(root) / ".local/leaderboard-app"
            subprocess.run([sys.executable, "-E", "-S", "leaderboard.py", "--help"],
                           cwd=app, stdout=subprocess.DEVNULL, check=True)

    def test_v9_boards_wait_for_the_timing_check(self):
        from agent_world.leaderboard import TIMING_CHECK_RECIPES
        self.assertIn("participant-v9", TIMING_CHECK_RECIPES)
        self.assertNotIn("participant-v8-revised", TIMING_CHECK_RECIPES)
