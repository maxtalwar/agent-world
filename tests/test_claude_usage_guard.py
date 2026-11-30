import importlib.util
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "claude_usage_guard", Path(__file__).resolve().parents[1] / "scripts/claude-usage-guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def cli_output(*events):
    return SimpleNamespace(stdout="\n".join(json.dumps(e) for e in events))


class ClaudeUsageGuardTests(unittest.TestCase):
    def test_probe_reads_five_hour_utilization_from_the_cli(self):
        event = {"type": "rate_limit_event", "rate_limit_info": {
            "status": "allowed", "unifiedWindows": {"five_hour": {"utilization": 0.18}}}}
        with patch.object(guard.subprocess, "run", return_value=cli_output({"type": "system"}, event)):
            self.assertAlmostEqual(guard.probe_percent(), 18.0)

    def test_probe_treats_a_rejected_window_as_full(self):
        event = {"type": "rate_limit_event", "rate_limit_info": {"status": "rejected", "rateLimitType": "five_hour"}}
        with patch.object(guard.subprocess, "run", return_value=cli_output(event)):
            self.assertEqual(guard.probe_percent(), 100.0)

    def test_probe_without_utilization_is_an_error(self):
        with patch.object(guard.subprocess, "run", return_value=cli_output({"type": "result"})):
            with self.assertRaises(ValueError):
                guard.probe_percent()

    def test_projection_pauses_ahead_of_a_fast_burn(self):
        # 10 percentage points per minute: at 65% a three-minute lead reaches 95%.
        readings = [(0, 45.0), (60, 55.0), (120, 65.0)]
        self.assertAlmostEqual(guard.projected(readings, 65.0, 180), 95.0)
        self.assertEqual(guard.projected(readings[-1:], 65.0, 180), 65.0)
        self.assertEqual(guard.projected([(0, 40.0), (60, 30.0)], 30.0, 180), 30.0)


if __name__ == "__main__":
    unittest.main()
