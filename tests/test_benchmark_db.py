import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from agent_world.benchmark_db import _latency_summary, build_database, verify_database
from agent_world.benchmarks import score_benchmark_counts


class BenchmarkDatabaseTests(unittest.TestCase):
    def test_committed_database_matches_catalog_and_preserves_leaderboard(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        database = repo_root / "data/model-benchmarks.sqlite"
        catalog = repo_root / "data/run-sources.json"
        expected_leaderboard_sha256 = "61bb2221be39743a133e95a5a596f0abe8cb175bf2b11774ce60d0ed09b5757f"
        verification = verify_database(database)
        self.assertEqual(verification["integrity"], "ok")
        self.assertEqual(verification["foreign_key_errors"], 0)
        with sqlite3.connect(database) as connection:
            catalog_digest = connection.execute(
                "SELECT value FROM database_metadata WHERE key = 'catalog_sha256'"
            ).fetchone()[0]
            # List cost is repriced whenever a rate card is re-verified; pin the scored columns only.
            rows = connection.execute(
                "SELECT rank, model, execution, competence, entrepreneurship, reasoning_tokens_per_decision, "
                "reasoning_tokens_estimated, controlled_variant FROM leaderboard WHERE suite = 'participant-v6' ORDER BY rank"
            ).fetchall()
        self.assertEqual(catalog_digest, hashlib.sha256(catalog.read_bytes()).hexdigest())
        digest = hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
        self.assertEqual(len(rows), 20)
        self.assertEqual(digest, expected_leaderboard_sha256)

    def test_committed_protocols_have_independent_contiguous_ranks(self):
        from agent_world.benchmark_db import format_leaderboard
        database = Path(__file__).resolve().parents[1] / "data/model-benchmarks.sqlite"
        with sqlite3.connect(database) as connection:
            for suite, count in [("participant-v6", 20), ("participant-v7", 7)]:
                ranks = [r[0] for r in connection.execute(
                    "SELECT rank FROM leaderboard WHERE suite=? ORDER BY rank", (suite,))]
                self.assertEqual(ranks, list(range(1, count + 1)))
        output = format_leaderboard(database, "participant-v7")
        self.assertIn("Muse Spark 1.2", output)
        self.assertNotIn("Fable 5", output)

    def test_partial_attempts_are_pinned_and_never_count_as_new_decisions(self):
        from agent_world.benchmark_db import _run_record
        from agent_world.leaderboard_pricing import UsageCache
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = root / "run-report.json"
            report.write_text(json.dumps({"benchmarks": {"protocol": {"scoring_policy": "outcome-production"}}}))
            row = {"record_id": "done", "agent_id": "a", "tick": 1, "duration_seconds": 3,
                   "provider": "codex_cli", "model": "gpt-6-astra", "prompt_tokens": 1000}
            (root / "run-usage.jsonl").write_text(json.dumps(row))
            partial = root / "run-usage-partial-tick-1.jsonl"
            partial.write_text(json.dumps(row) + "\n" + json.dumps(dict(row, record_id="retry")))
            spec = {"seed": 11, "report_path": report.name, "partial_usage": [
                {"path": partial.name, "sha256": hashlib.sha256(partial.read_bytes()).hexdigest()}]}
            model = {"model_key": "fixture"}
            run, cohorts, attempts, _, _ = _run_record(root, model, spec)
            self.assertEqual([r.get("committed", True) for r in attempts], [True, False])
            self.assertEqual((run["calls"], run["prompt_tokens"]), (1, 1000))
            self.assertEqual(run["latency_mean_seconds"], 6)
            self.assertEqual(cohorts[0]["latency_mean_seconds"], 6)
            cache = UsageCache(Path(__file__).resolve().parents[1])
            cache.refresh([report])
            cost, timing = cache.get(report)
            self.assertIsNotNone(cost)
            self.assertEqual(cost, run["api_list_cost_usd"])
            self.assertEqual(timing["decision_seconds"], [6])
            partial.write_text(json.dumps(row))
            with self.assertRaisesRegex(ValueError, "Partial usage"):
                _run_record(root, model, spec)
            cache.refresh([report])
            self.assertEqual(cache.get(report)[1]["decision_seconds"], [3])
            self.assertEqual(cache.get(report)[0], cost / 2)

    def test_latency_summary_uses_interpolated_percentiles(self) -> None:
        summary = _latency_summary([1, 3])

        self.assertEqual(summary["samples"], 2)
        self.assertEqual(summary["mean"], 2)
        self.assertEqual(summary["median"], 2)
        self.assertAlmostEqual(summary["p95"], 2.9)
        self.assertEqual(summary["max"], 3)

    def test_builds_queryable_run_decision_tick_and_model_layers(self) -> None:
        raw = {
            "initial_agents": 1,
            "possible_agent_ticks": 10,
            "observed_agent_ticks": 10,
            "decisions": 2,
            "decision_failures": 0,
            "model_output_failures": 0,
            "external_decision_failures": 0,
            "submitted_actions": 4,
            "contention_failures": 0,
            "submitted_actions_excluding_contention": 4,
            "engine_invalid_proposals": 0,
            "invalid_proposals": 0,
            "action_point_overruns": 0,
            "initial_endowment_value": 13.5,
            "terminal_economic_value": 20,
            "living_agents": 1,
            "endpoint_health_points": 80,
            "endpoint_health_capacity": 100,
            "living_terminal_economic_value": 20,
            "purposeful_agent_ticks": 8,
            "venture_initiatives": 1,
            "venture_initiatives_by_type": {"offer_trade": 1},
            "enterprise_supply_value": 2,
            "enterprise_supply_by_source": {
                "net_goods_supplied_to_others": 2,
                "net_service_income": 0,
            },
            "own_capital_output_value": 0,
            "informal_transfer_value": 0,
        }
        scores = score_benchmark_counts(raw)
        report = {
            "run": {"completed": True, "final_tick": 50, "target_ticks": 50},
            "benchmarks": {
                "cohorts": {
                    "cohort-1": {
                        "model": "test-model",
                        "provider": "test-provider",
                        "brain": "test-brain",
                        "reasoning_effort": "medium",
                        "scores": scores,
                        "raw": raw,
                        "diagnostics": {"communications": 3, "groups_created": 0},
                    }
                },
                "trial": {"declared_protocol": "participant-v6"},
            },
            "usage": {"reasoning_tokens_estimated": False, "cache_hit_rate_pct": 25},
            "reliability": {
                "benchmark_integrity_status": "valid",
                "quality_status": "clean",
                "quality_flags": [],
                "usage_record_coverage_pct": 100,
                "decision_attempts": 2,
                "decision_failure_rate_pct": 0,
                "invalid_action_rate_pct": 0,
                "contention_failure_rate_pct": 0,
            },
            "survival": {"dead": 0},
            "structures": {
                "complete": {"farm_plot": 1},
                "in_progress": {},
                "coop_builds": [],
            },
            "economy": {
                "access_grants": 0,
                "trades": {"offered": 1, "accepted": 0, "conversion_rate_pct": 0},
                "gifts": 0,
                "construction": {"contributions": {"events": 1}},
                "institutions": {},
            },
            "actions": {"counts": {"gather": 4}},
        }
        usage = [
            {
                "tick": 0,
                "agent_id": "agent-1",
                "time": 10,
                "duration_seconds": 1,
                "provider": "test-provider",
                "model": "test-model",
                "prompt_tokens": 100,
                "cached_tokens": 25,
                "completion_tokens": 5,
                "reasoning_tokens": 10,
            },
            {
                "tick": 0,
                "agent_id": "agent-2",
                "time": 12,
                "duration_seconds": 3,
                "provider": "test-provider",
                "model": "test-model",
                "prompt_tokens": 100,
                "cached_tokens": 25,
                "completion_tokens": 5,
                "reasoning_tokens": 20,
            },
        ]
        manifest = {
            "started_at_utc": "2026-08-02T00:00:00+00:00",
            "ended_at_utc": "2026-08-02T00:00:10+00:00",
            "concurrency": {"global": 2},
            "population": {
                "total_agents": 2,
                "groups": [{"id": "cohort-1", "count": 2, "max_workers": 2}],
            },
        }
        catalog = {
            "schema_version": 2,
            "suite": "participant-v6",
            "scoring_revision": 2,
            "models": [
                {
                    "model_key": "test-model",
                    "label": "Test Model",
                    "runs": [{"seed": 11, "report_path": "run-report.json"}],
                }
            ],
        }

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "run-report.json").write_text(json.dumps(report), encoding="utf-8")
            (root / "run-usage.jsonl").write_text(
                "".join(json.dumps(row) + "\n" for row in usage), encoding="utf-8"
            )
            (root / "run-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            database = root / "benchmarks.sqlite"

            build_database(root / "catalog.json", database, repo_root=root)
            # Determinism must be tested from self-contained evidence. The full
            # historical catalog deliberately references ignored operator artifacts.
            second = root / "second.sqlite"
            build_database(root / "catalog.json", second, repo_root=root)
            self.assertEqual(database.read_bytes(), second.read_bytes())

            verification = verify_database(database)
            self.assertEqual(verification["integrity"], "ok")
            self.assertEqual(verification["decisions"], 2)
            self.assertEqual(verification["latency_coverage_pct"], 100)
            connection = sqlite3.connect(database)
            run = connection.execute(
                "SELECT latency_mean_seconds, latency_p95_seconds, wall_clock_seconds, "
                "usage_observed_span_seconds "
                "FROM runs"
            ).fetchone()
            tick = connection.execute(
                "SELECT concurrent_wall_span_seconds, deciding_agent_count, "
                "concurrent_wall_span_per_deciding_agent_seconds, "
                "concurrent_wall_span_per_configured_agent_seconds, "
                "concurrent_wall_span_per_worker_batch_seconds FROM tick_metrics"
            ).fetchone()
            model = connection.execute(
                "SELECT reasoning_tokens_per_decision, net_living_value_created, "
                "tick_wall_per_deciding_agent_median_seconds, "
                "tick_wall_per_worker_batch_median_seconds "
                "FROM model_results"
            ).fetchone()
            connection.close()

            self.assertEqual(run[0], 2)
            self.assertAlmostEqual(run[1], 2.9)
            self.assertEqual(run[2], 10)
            self.assertEqual(run[3], 3)
            self.assertEqual(tick[0], 3)
            self.assertEqual(tick[1], 2)
            self.assertEqual(tick[2], 1.5)
            self.assertEqual(tick[3], 1.5)
            self.assertEqual(tick[4], 3)
            self.assertEqual(model[0], 15)
            self.assertEqual(model[1], 6.5)
            self.assertEqual(model[2], 1.5)
            self.assertEqual(model[3], 3)

    def test_mixed_population_and_unscored_experiment_ingest(self) -> None:
        report = {
            "run": {"completed": True, "final_tick": 5, "target_ticks": 5},
            "population": {
                "assignments": {"agent-1": "sol", "agent-2": "luna"},
                "cohorts": {
                    "sol": {"agents": ["agent-1"], "model": "gpt-sol", "living": 1, "dead": 0},
                    "luna": {"agents": ["agent-2"], "model": "gpt-luna", "living": 1, "dead": 0},
                },
            },
            "reliability": {"quality_flags": [], "usage_record_coverage_pct": 100},
            "survival": {"dead": 0},
            "structures": {"complete": {}, "in_progress": {}, "coop_builds": []},
            "economy": {"trades": {}, "institutions": {}, "construction": {}},
            "actions": {"counts": {}},
        }
        usage = [
            {"tick": 0, "agent_id": "agent-1", "time": 10, "duration_seconds": 1, "model": "gpt-sol"},
            {"tick": 0, "agent_id": "agent-2", "time": 11, "duration_seconds": 2, "model": "gpt-luna"},
        ]
        manifest = {
            "status": "completed",
            "started_at_utc": "2026-08-02T00:00:00+00:00",
            "ended_at_utc": "2026-08-02T00:00:10+00:00",
            "config": {"width": 16, "height": 16, "specialization_mode": "specialists"},
            "population": {
                "total_agents": 2,
                "assignments": {"agent-1": "sol", "agent-2": "luna"},
                "groups": [
                    {"id": "sol", "model": "gpt-sol", "count": 1, "max_workers": 1},
                    {"id": "luna", "model": "gpt-luna", "count": 1, "max_workers": 1},
                ],
            },
        }
        catalog = {
            "schema_version": 2,
            "experiments": [
                {
                    "experiment_id": "mixed-study",
                    "title": "Mixed population",
                    "question": "How do two cohorts interact?",
                    "design": {"mix": ["1+1"]},
                    "status": "completed",
                    "runs": [
                        {
                            "run_id": "mixed-run",
                            "seed": 11,
                            "report_path": "run-report.json",
                            "factors": {"mix": "1+1"},
                        }
                    ],
                }
            ],
            "models": [],
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "run-report.json").write_text(json.dumps(report), encoding="utf-8")
            (root / "run-usage.jsonl").write_text(
                "".join(json.dumps(row) + "\n" for row in usage), encoding="utf-8"
            )
            (root / "run-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            database = root / "metrics.sqlite"
            build_database(root / "catalog.json", database, repo_root=root)

            connection = sqlite3.connect(database)
            cohorts = connection.execute(
                "SELECT cohort_id, model, execution FROM run_cohorts ORDER BY cohort_id"
            ).fetchall()
            decisions = connection.execute(
                "SELECT agent_id, cohort_id FROM decisions ORDER BY agent_id"
            ).fetchall()
            evidence = connection.execute(
                "SELECT kind, competence FROM evidence WHERE run_id = 'mixed-run'"
            ).fetchone()
            connection.close()
            self.assertEqual(cohorts, [("luna", "gpt-luna", None), ("sol", "gpt-sol", None)])
            self.assertEqual(decisions, [("agent-1", "sol"), ("agent-2", "luna")])
            self.assertEqual(evidence, ("experiment", None))

    def test_excluded_controlled_variant_is_evidence_not_leaderboard(self) -> None:
        report = {
            "run": {"completed": True, "final_tick": 1, "target_ticks": 1},
            "benchmarks": {
                "cohorts": {
                    "cohort-1": {
                        "agents": ["agent-1"],
                        "model": "variant-model",
                        "raw": {},
                        "scores": {},
                    }
                },
                "trial": {"declared_protocol": "test-protocol"},
            },
            "reliability": {"quality_flags": []},
            "structures": {"complete": {}, "in_progress": {}, "coop_builds": []},
            "economy": {"trades": {}, "institutions": {}, "construction": {}},
        }
        manifest = {
            "population": {
                "total_agents": 1,
                "groups": [{"id": "cohort-1", "model": "variant-model", "count": 1}],
            }
        }
        catalog = {
            "schema_version": 2,
            "models": [
                {
                    "model_key": "variant-model",
                    "label": "Variant Model",
                    "controlled_variant": True,
                    "leaderboard_eligible": False,
                    "runs": [
                        {
                            "seed": 11,
                            "report_path": "run-report.json",
                            "included_in_model_result": False,
                        }
                    ],
                }
            ],
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "run-report.json").write_text(json.dumps(report), encoding="utf-8")
            (root / "run-usage.jsonl").write_text("", encoding="utf-8")
            (root / "run-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            database = root / "metrics.sqlite"
            build_database(root / "catalog.json", database, repo_root=root)

            connection = sqlite3.connect(database)
            evidence = connection.execute("SELECT kind FROM evidence").fetchone()
            leaderboard_count = connection.execute("SELECT count(*) FROM leaderboard").fetchone()[0]
            connection.close()
            self.assertEqual(evidence, ("controlled_variant",))
            self.assertEqual(leaderboard_count, 0)


if __name__ == "__main__":
    unittest.main()
