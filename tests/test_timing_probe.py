import hashlib
import json
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from agent_world.interface import build_observation, build_dynamic_observation
from agent_world.timing_probe import evenly_spaced, prepared_observation, recorded_prompts
from tests.test_hidden_world import engine


class TimingProbeTests(unittest.TestCase):
    def test_evenly_spaced_sampling(self):
        self.assertEqual(evenly_spaced(list(range(10)), 3), [0, 3, 6])
        self.assertEqual(evenly_spaced([1, 2], 5), [1, 2])

    def test_recorded_prompts_pair_observation_and_prompt(self):
        events = [
            {"type": "agent_observation", "tick": 3, "actor_id": "agent-1",
             "data": {"format": "compact_dynamic_v2", "observation": {"x": 1}}},
            {"type": "agent_prompt", "tick": 3, "actor_id": "agent-1",
             "data": {"dynamic_sha256": "d", "static_context_sha256": "s"}},
            {"type": "agent_prompt", "tick": 4, "actor_id": "agent-2", "data": {}},
        ]
        self.assertEqual(recorded_prompts(events), [{"tick": 3, "agent_id": "agent-1", "observation": {"x": 1},
                                                     "dynamic_sha256": "d", "static_context_sha256": "s"}])

    def test_prepared_observation_reproduces_the_recorded_prompt_exactly(self):
        from agent_world.interface import build_static_context
        world = engine(hidden_world_mode="seeded-v3")
        dynamic = build_dynamic_observation(build_observation(world.state, "agent-1"))
        dynamic_json = json.dumps(dynamic, separators=(",", ":"), sort_keys=True)
        static = build_static_context(build_observation(world.state, "agent-1")["world"])
        prompt = {"tick": 0, "agent_id": "agent-1", "observation": dynamic,
                  "dynamic_sha256": hashlib.sha256(dynamic_json.encode()).hexdigest(),
                  "static_context_sha256": hashlib.sha256(static.encode()).hexdigest()}
        self.assertEqual(prepared_observation(world, prompt).dynamic_json, dynamic_json)
        with self.assertRaises(ValueError):
            prepared_observation(world, {**prompt, "dynamic_sha256": "0" * 64})


if __name__ == "__main__":
    unittest.main()


class AutomaticTimingCheckTests(unittest.TestCase):
    def job(self, **overrides):
        return {"run_id": "demo", "kind": "benchmark", "recipe": "participant-v9", **overrides}

    def test_finished_v9_benchmark_starts_a_detached_check(self):
        from agent_world.timing_probe import start_after_finalization
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "runs/jobs/demo").mkdir(parents=True)
            launched = []
            self.assertTrue(start_after_finalization(self.job(), Path(root), popen=lambda *a, **k: launched.append((a, k))))
            command = launched[0][0][0]
            self.assertEqual(command[1:4], ["-m", "agent_world.timing_probe", "demo"])
            self.assertIn("--retry-hours", command)
            self.assertTrue(launched[0][1]["start_new_session"])

    def test_other_boards_experiments_and_checked_runs_are_skipped(self):
        from agent_world.timing_probe import start_after_finalization
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "runs/jobs/demo").mkdir(parents=True)
            never = lambda *a, **k: self.fail("should not launch")
            self.assertFalse(start_after_finalization(self.job(recipe="participant-v8-revised"), Path(root), popen=never))
            self.assertFalse(start_after_finalization(self.job(kind="experiment"), Path(root), popen=never))
            (Path(root) / "runs/jobs/demo/timing-probe.json").write_text("{}")
            self.assertFalse(start_after_finalization(self.job(), Path(root), popen=never))

    def test_retries_until_the_check_succeeds(self):
        from agent_world import timing_probe
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "runs/jobs/demo").mkdir(parents=True)
            outcomes = [RuntimeError("Every probe decision failed"), {"mean_seconds": 5.0}]
            def fake(*a, **k):
                outcome = outcomes.pop(0)
                if isinstance(outcome, Exception):
                    raise outcome
                return outcome
            sleeps = []
            with patch.object(timing_probe, "probe", side_effect=fake):
                result = timing_probe.probe_until_done("demo", root=Path(root), retry_hours=2, sleep=sleeps.append)
            self.assertEqual(result, {"mean_seconds": 5.0})
            self.assertEqual(sleeps, [timing_probe.RETRY_SECONDS])

    def test_dashboard_waits_for_the_same_boards(self):
        from agent_world import leaderboard, timing_probe
        self.assertEqual(leaderboard.TIMING_CHECK_RECIPES, timing_probe.TIMING_CHECK_RECIPES)
