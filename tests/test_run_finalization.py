from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_world.run_finalization import (
    _classify_v6_gifts,
    _validate_v6_rows,
    finalize_job,
    start_finalization,
)


class V6ClassificationValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.gift = {
            "type": "gift",
            "tick": 7,
            "actor_id": "agent-1",
            "message": "Paying for shelter access now.",
            "data": {"to": "agent-2", "items": {"coin": 3}},
        }

    def test_normalizes_schema_item_entries_to_frozen_items(self) -> None:
        output = {
            "classifications": [
                {
                    "gift_index": 0,
                    "tick": 7,
                    "giver": "agent-1",
                    "recipient": "agent-2",
                    "item_entries": [{"resource": "coin", "quantity": 3}],
                    "verdict": "payment_for_service",
                    "evidence_quote": "Paying for shelter access now.",
                    "reasoning": "The ledger explicitly names consideration.",
                }
            ]
        }
        rows = _validate_v6_rows(output, [self.gift], [self.gift])
        self.assertEqual(rows[0]["items"], {"coin": 3})
        self.assertNotIn("item_entries", rows[0])

    def test_rejects_commercial_verdict_without_ledger_quote(self) -> None:
        output = {
            "classifications": [
                {
                    "gift_index": 0,
                    "tick": 7,
                    "giver": "agent-1",
                    "recipient": "agent-2",
                    "item_entries": [{"resource": "coin", "quantity": 3}],
                    "verdict": "payment_for_service",
                    "evidence_quote": "inferred but absent",
                    "reasoning": "Inference only.",
                }
            ]
        }
        with self.assertRaisesRegex(ValueError, "verbatim ledger evidence"):
            _validate_v6_rows(output, [self.gift], [self.gift])


class FinalizationRootTests(unittest.TestCase):
    def test_shared_job_uses_canonical_evidence_catalog(self):
        from agent_world.run_finalization import _evidence_root
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            job_dir = root / "runs/jobs/test"
            job_dir.mkdir(parents=True)
            source = root / "source"
            source.mkdir()
            (source / "runs").symlink_to(root / "runs", target_is_directory=True)
            self.assertEqual(_evidence_root({"source_root": str(source),
                "job_dir": str(source / "runs/jobs/test")}), root)

    def test_report_generation_uses_original_source_not_recovery_source(self):
        from agent_world.run_finalization import _write_job_report
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            (source / "agent_world").mkdir()
            (source / "agent_world/run_report.py").write_text("")
            stem = source / "runs/test/run"
            with patch("agent_world.run_finalization.subprocess.run", return_value=Mock(stdout='{"run":{"completed":true}}')) as run:
                report = _write_job_report({"source_root": str(source), "execution_root": "/different/recovery"},
                                           {"target_ticks": 60}, stem)
            self.assertTrue(report["run"]["completed"])
            self.assertEqual(run.call_args.kwargs["cwd"], source)
            self.assertEqual(run.call_args.args[0][-2:], [str(stem), "60"])

    def test_report_generation_prefers_the_cell_checkout_at_the_launch_commit(self):
        import subprocess
        from agent_world.run_finalization import _launch_source
        with tempfile.TemporaryDirectory() as temp:
            worktree = Path(temp) / "cell"
            (worktree / "agent_world").mkdir(parents=True)
            (worktree / "agent_world/run_report.py").write_text("")
            git = lambda *a: subprocess.run(["git", "-C", str(worktree), *a], check=True, capture_output=True, text=True).stdout.strip()
            git("init", "-q"); git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "launch")
            launch = git("rev-parse", "HEAD")
            cell = {"worktree": str(worktree), "target_ticks": 80}
            self.assertEqual(_launch_source({"launch_commit": launch}, cell), worktree.resolve())
            self.assertIsNone(_launch_source({"launch_commit": "0" * 40}, cell))
            self.assertIsNone(_launch_source({"launch_commit": launch}, {"target_ticks": 80}))

    def test_leaderboard_uses_simulation_source_before_recovery_tooling(self):
        from agent_world.leaderboard import LeaderboardStore
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            original = root / "original"
            (original / "agent_world").mkdir(parents=True)
            (original / "agent_world/benchmarks.py").write_text("")
            store = LeaderboardStore(root)
            job = {"run_id": "test", "protocol": "participant-v8-revised", "cells": [],
                   "source_root": str(original), "execution_root": str(root / "recovery")}
            with patch("agent_world.leaderboard.subprocess.run", return_value=Mock(stdout='{"results":[],"rejected":[]}')) as run:
                store.aggregate(job, [], ())
            self.assertEqual(run.call_args.kwargs["cwd"], original)

    def test_missing_original_source_is_not_silently_replaced(self):
        from agent_world.run_finalization import _write_job_report
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "Original report source is unavailable"):
                _write_job_report({"source_root": temp}, {"target_ticks": 60}, Path(temp)/"run")


class ManagedFinalizationTests(unittest.TestCase):
    @patch("agent_world.run_finalization.subprocess.run")
    @patch("agent_world.run_finalization.shutil.which", return_value="/usr/bin/tmux")
    @patch("agent_world.run_finalization._tmux_active", side_effect=[False, True])
    @patch("agent_world.run_finalization.load_job")
    def test_finalization_launches_under_detached_supervisor(
        self, load_job, _active, _which, run
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            job_dir = root / "runs" / "jobs" / "test"
            job_dir.mkdir(parents=True)
            load_job.return_value = {
                "run_id": "test",
                "source_root": str(root),
                "job_dir": str(job_dir),
            }
            result = start_finalization("test")
            self.assertEqual(result["status"], "launched")
            saved = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["finalization_supervisor"]["status"], "running")
            self.assertIn("run_finalization worker test", (job_dir / "finalize.sh").read_text())
            run.assert_called_once()

    @patch("agent_world.run_finalization.subprocess.run")
    @patch("agent_world.run_finalization.shutil.which", return_value="/usr/bin/tmux")
    @patch("agent_world.run_finalization.load_job")
    def test_manual_finalization_refuses_controller_owned_attempt(
        self, load_job, _which, run
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            job_dir = root / "runs" / "jobs" / "test"
            job_dir.mkdir(parents=True)
            load_job.return_value = {
                "run_id": "test",
                "source_root": str(root),
                "job_dir": str(job_dir),
                "controller": {
                    "finalization_in_progress_signature": [11, 41],
                },
            }

            with self.assertRaisesRegex(
                RuntimeError, "Automatic finalization is already running"
            ):
                start_finalization("test")

            run.assert_not_called()

    def test_existing_failed_v6_attempt_prevents_rejudge(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            events = root / "run.jsonl"
            events.write_text(json.dumps({"type": "gift"}) + "\n", encoding="utf-8")
            (root / "gift-classification-attempt.json").write_text(
                json.dumps({"status": "failed"}), encoding="utf-8"
            )
            with self.assertRaisesRegex(RuntimeError, "Refusing to re-judge"):
                _classify_v6_gifts({"events": str(events)}, root)

    def _cell(self, root: Path, seed: int) -> dict:
        output = root / f"seed-{seed}"
        output.mkdir()
        events = output / "run.jsonl"
        events.write_text(
            json.dumps(
                {
                    "type": "gift",
                    "tick": 3,
                    "actor_id": "agent-1",
                    "message": "A declared gift.",
                    "data": {"to": "agent-2", "items": {"food": 1}, "kind": "gift"},
                }
            )
            + "\n",
            encoding="utf-8",
        )
        snapshot = output / "run-snapshot.json"
        snapshot.write_text(json.dumps({"tick": 50}), encoding="utf-8")
        manifest = output / "run-manifest.json"
        manifest.write_text(
            json.dumps({"status": "completed", "resolved_models": {"glm-5.3": 500}}),
            encoding="utf-8",
        )
        return {
            "id": f"seed-{seed}",
            "seed": seed,
            "target_ticks": 50,
            "events": str(events),
            "snapshot": str(snapshot),
            "run_manifest": str(manifest),
            "checkpoint": str(output / "run-checkpoint.pkl"),
            "log": str(output / "run.log"),
            "session": None,
        }

    @patch("agent_world.run_finalization.write_report")
    @patch("agent_world.run_finalization.load_run_files", return_value=([], {}, []))
    @patch("agent_world.run_finalization.cell_status")
    @patch("agent_world.run_finalization.load_job")
    def test_v7_two_clean_seeds_finalize_ready(
        self, load_job, status, _load_files, write_report
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            job_dir = root / "runs" / "jobs" / "test"
            job_dir.mkdir(parents=True)
            cells = [self._cell(root, 11), self._cell(root, 41)]
            load_job.return_value = {
                "schema_version": 1,
                "run_id": "test",
                "kind": "benchmark",
                "protocol": "participant-v7",
                "launch_commit": "a" * 40,
                "job_dir": str(job_dir),
                "config": {"model": {"id": "glm-5.3"}},
                "controller": {"finalization_retry_count": 3, "finalization_error": "old path error"},
                "finalization_supervisor": {"status": "failed", "error": "old path error"},
                "cells": cells,
            }
            status.return_value = {
                "state": "completed",
                "supervisor_active": False,
            }
            write_report.return_value = {
                "run": {"completed": True, "final_tick": 50},
                "reliability": {
                    "benchmark_integrity_status": "clean",
                    "usage_record_coverage_pct": 100.0,
                },
                "benchmarks": {"protocol": {"id": "participant-v7"}, "trial": {"protocol_compliant": True}},
                "usage": {"total_cost_usd": 0},
            }
            result = finalize_job("test", root=root)
            self.assertEqual(result["analysis_readiness"]["status"], "ready")
            self.assertEqual(result["analysis_readiness"]["completed_seeds"], [11, 41])
            saved = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["analysis_readiness"]["status"], "ready")
            self.assertEqual(saved["controller"]["last_finalization_signature"], [11, 41])
            self.assertEqual(saved["controller"]["finalization_retry_count"], 0)
            self.assertNotIn("finalization_error", saved["controller"])
            self.assertNotIn("error", saved["finalization_supervisor"])

    @patch("agent_world.run_finalization._classify_v6_gifts")
    @patch("agent_world.run_finalization.cell_status")
    @patch("agent_world.run_finalization.load_job")
    def test_v6_dry_run_reports_classifier_blocker_without_model_call(
        self, load_job, status, classify
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            job_dir = root / "runs" / "jobs" / "test"
            job_dir.mkdir(parents=True)
            cell = self._cell(root, 11)
            report_path = Path(cell["events"]).with_name("run-report.json")
            report_path.write_text(
                json.dumps(
                    {
                        "run": {"completed": True, "final_tick": 50},
                        "reliability": {
                            "benchmark_integrity_status": "clean",
                            "usage_record_coverage_pct": 100.0,
                        },
                        "benchmarks": {"protocol": {"id": "participant-v7"}, "trial": {"protocol_compliant": True}},
                        "usage": {"total_cost_usd": 0},
                    }
                ),
                encoding="utf-8",
            )
            load_job.return_value = {
                "schema_version": 1,
                "run_id": "test",
                "kind": "benchmark",
                "protocol": "participant-v6",
                "launch_commit": "a" * 40,
                "source_root": str(root),
                "job_dir": str(job_dir),
                "config": {"model": {"id": "glm-5.3"}},
                "cells": [cell],
            }
            status.return_value = {"state": "completed", "supervisor_active": False}
            result = finalize_job("test", root=root, dry_run=True)
            classify.assert_not_called()
            self.assertFalse(
                result["analysis_readiness"]["transfer_accounting"]["complete"]
            )
            self.assertTrue(
                any("transfer accounting" in blocker for blocker in result["analysis_readiness"]["blockers"])
            )





class RecipeFinalizationTests(unittest.TestCase):
    def test_api_cost_is_independent_of_subscription_charge(self):
        from agent_world.run_finalization import _audit_report
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "manifest.json"
            manifest.write_text(json.dumps({"resolved_models": {"fixture": 1}}))
            cell = {"seed": 11, "target_ticks": 60, "run_manifest": str(manifest)}
            job = {"config": {"model": {"id": "fixture"}}}
            priced = {"available": True, "cost_usd": {"total": 7.25},
                      "rate_card": {"effective_date": "2026-09-05"}}
            cases = [
                ({"total_cost_usd": 0, "attempted_token_cost": priced}, 7.25),
                ({"total_cost_usd": 5, "estimated_cost": priced}, 7.25),
                ({"total_cost_usd": 5}, None),
                ({"total_cost_usd": 0, "estimated_cost": priced,
                  "attempted_token_cost": {"available": False}}, None),
                ({"estimated_cost": {"available": True, "cost_usd": {"total": 0}}}, 0),
            ]
            for usage, expected in cases:
                with self.subTest(usage=usage):
                    report = {"run": {"completed": True, "final_tick": 60},
                              "reliability": {"benchmark_integrity_status": "clean",
                                              "usage_record_coverage_pct": 100.0},
                              "usage": usage}
                    result = _audit_report(job, cell, report)
                    self.assertEqual(result["api_list_cost_usd"], expected)
                    self.assertEqual(result["provider_reported_cost_usd"], usage.get("total_cost_usd"))
                    self.assertEqual(result["cost_accounting"],
                                     "api_list_derived" if expected is not None
                                     else "unavailable_no_matching_api_rate_card")

    def test_requested_identity_is_sufficient_without_response_attestation(self):
        from agent_world.run_finalization import _audit_report
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "manifest.json"
            cell = {"seed": 11, "target_ticks": 50, "run_manifest": str(manifest)}
            job = {"config": {"model": {"id": "requested-model"}}}
            report = {
                "run": {"completed": True, "final_tick": 50},
                "reliability": {"benchmark_integrity_status": "clean",
                                "usage_record_coverage_pct": 100.0},
            }
            for resolved, expected in [
                ({"unknown": 10}, "requested_only"),
                ({}, "requested_only"),
                ({"requested-model": 10}, "verified"),
                ({"different-model": 10}, "needs_review"),
                ({"requested-model": 9, "different-model": 1}, "needs_review"),
            ]:
                with self.subTest(resolved=resolved):
                    manifest.write_text(json.dumps({"resolved_models": resolved}))
                    result = _audit_report(job, cell, report)
                    self.assertEqual(result["model_provenance"]["status"], expected)
                    self.assertEqual(bool(result["blockers"]), expected == "needs_review")
            job["config"]["model"]["id"] = None
            self.assertEqual(_audit_report(job, cell, report)["model_provenance"]["status"],
                             "needs_review")

    def test_grok_alias_is_exact_and_provider_scoped(self):
        from agent_world.run_finalization import _audit_report
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "manifest.json"
            cell = {"seed": 11, "target_ticks": 50, "run_manifest": str(manifest)}
            report = {"run": {"completed": True, "final_tick": 50},
                      "reliability": {"benchmark_integrity_status": "clean",
                                      "usage_record_coverage_pct": 100.0}}
            for brain, returned, accepted in [
                ("grok", "grok-4.5-build", True),
                ("grok", "grok-4.6-build", False),
                ("codex", "grok-4.5-build", False),
            ]:
                manifest.write_text(json.dumps({"resolved_models": {returned: 10}}))
                job = {"config": {"model": {"brain": brain, "id": "grok-4.5"}}}
                self.assertEqual(not _audit_report(job, cell, report)["blockers"], accepted)

    def test_finalization_checks_recipe_identity_and_digest(self):
        from agent_world.run_finalization import _audit_report
        from agent_world.protocols import get_recipe
        recipe = get_recipe("participant-v6")
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "manifest.json"
            manifest.write_text(json.dumps({"resolved_models": {"fixture": 10}}))
            cell = {"seed": 11, "target_ticks": 50, "run_manifest": str(manifest)}
            job = {"protocol": recipe.id, "recipe_fingerprint_sha256": recipe.digest,
                   "config": {"model": {"id": "fixture"}}}
            report = {
                "run": {"completed": True, "final_tick": 50},
                "reliability": {"benchmark_integrity_status": "clean", "usage_record_coverage_pct": 100.0},
                "benchmarks": {
                    "protocol": {"id": recipe.id, "recipe_fingerprint_sha256": recipe.digest},
                    "trial": {"protocol_compliant": True},
                },
            }
            self.assertEqual(_audit_report(job, cell, report)["blockers"], [])
            for field, wrong in (("id", "participant-v7"), ("recipe_fingerprint_sha256", "changed")):
                with self.subTest(field=field):
                    original = report["benchmarks"]["protocol"][field]
                    report["benchmarks"]["protocol"][field] = wrong
                    self.assertTrue(_audit_report(job, cell, report)["blockers"])
                    report["benchmarks"]["protocol"][field] = original


if __name__ == "__main__":
    unittest.main()
