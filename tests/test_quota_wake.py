import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from agent_world import session as session_module
from agent_world.claude_brain import ClaudeBrain
from agent_world.managed_observer import read_control
from agent_world.session import SimulationSession, provider_quota_available


def waiting_session(root, brains=()):
    session = SimulationSession.__new__(SimulationSession)
    session.writer = SimpleNamespace(events_path=Path(root) / "run.jsonl")
    session.engine = Mock()
    session.engine.state.tick = 12
    session.brains = {f"agent-{i}": brain for i, brain in enumerate(brains)}
    session.before_tick = None
    session._sleep = Mock()
    return session


class QuotaWakeTests(unittest.TestCase):
    def test_operator_wake_ends_the_wait_and_clears_the_request(self):
        with tempfile.TemporaryDirectory() as root:
            control = Path(root) / "operator-control.json"
            control.write_text(json.dumps({"action": "wake"}))
            session = waiting_session(root)
            self.assertEqual(session._sleep_for_quota(3600), "wake")
            self.assertEqual(read_control(control), "run")
            session._sleep.assert_not_called()
            self.assertEqual(session.engine.log_event.call_args.args[0], "run_quota_wake")

    def test_wait_ends_when_the_provider_reports_the_limit_lifted(self):
        with tempfile.TemporaryDirectory() as root:
            session = waiting_session(root)
            with patch.object(session_module, "provider_quota_available", side_effect=[False, True]) as probe:
                self.assertEqual(session._sleep_for_quota(7200), "wake")
            self.assertEqual(probe.call_count, 2)
            slept = sum(call.args[0] for call in session._sleep.call_args_list)
            self.assertEqual(slept, session_module.QUOTA_AVAILABILITY_PROBE_SECONDS * 2)

    def test_full_wait_without_wake_returns_none(self):
        with tempfile.TemporaryDirectory() as root:
            session = waiting_session(root)
            with patch.object(session_module, "provider_quota_available", return_value=False):
                self.assertIsNone(session._sleep_for_quota(90))
            self.assertEqual(sum(call.args[0] for call in session._sleep.call_args_list), 90)

    def test_claude_availability_requires_every_window_below_its_limit(self):
        brain = ClaudeBrain.__new__(ClaudeBrain)
        usage = {"limits": [{"kind": "session", "percent": 5}, {"kind": "weekly_all", "percent": 19}]}
        with patch("agent_world.claude_usage.read_claude_usage", return_value=usage):
            self.assertTrue(provider_quota_available([brain]))
        usage["limits"][0]["percent"] = 100
        with patch("agent_world.claude_usage.read_claude_usage", return_value=usage):
            self.assertFalse(provider_quota_available([brain]))
        with patch("agent_world.claude_usage.read_claude_usage", side_effect=OSError):
            self.assertFalse(provider_quota_available([brain]))

    def test_unknown_connectors_never_wake_on_their_own(self):
        self.assertFalse(provider_quota_available([object()]))
        self.assertFalse(provider_quota_available([]))

    def test_wake_command_marks_unfinished_cells(self):
        from agent_world import managed_runs
        with tempfile.TemporaryDirectory() as root:
            cells = []
            for seed in (11, 41):
                cell_dir = Path(root) / f"seed-{seed}"
                cell_dir.mkdir()
                cells.append({"id": f"seed-{seed}", "events": str(cell_dir / "run.jsonl")})
            states = {"seed-11": "running", "seed-41": "completed"}
            with patch.object(managed_runs, "load_job", return_value={"cells": cells}), \
                    patch.object(managed_runs, "cell_status", side_effect=lambda c: {"state": states[c["id"]]}):
                self.assertEqual(managed_runs.wake_job("demo"), ["seed-11"])
            self.assertEqual(read_control(Path(root) / "seed-11" / "operator-control.json"), "wake")
            self.assertFalse((Path(root) / "seed-41" / "operator-control.json").exists())


if __name__ == "__main__":
    unittest.main()
