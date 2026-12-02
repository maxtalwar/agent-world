import importlib.util
import unittest
from pathlib import Path
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location(
    "codex_usage_guard", Path(__file__).resolve().parents[1] / "scripts/codex-usage-guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
ARGS = SimpleNamespace(limit=93.0, weekly_limit=99.0)


def decide(**overrides):
    values = dict(five_hour=20.0, weekly=40.0, reached=False, balance=500.0, last_balance=500.0, expected=20.0)
    values.update(overrides)
    return guard.decide(args=ARGS, **values)


class CodexUsageGuardTests(unittest.TestCase):
    def test_room_in_both_windows_keeps_running(self):
        self.assertIsNone(decide())

    def test_stops_before_the_five_hour_limit_and_on_a_full_week(self):
        self.assertIn("projected", decide(five_hour=70.0, expected=95.0))
        self.assertIn("weekly", decide(weekly=99.0))
        self.assertIn("reached", decide(reached=True))

    def test_any_credit_spend_stops_the_run(self):
        self.assertIn("credits dropped", decide(balance=499.5))
        self.assertIsNone(decide(balance=500.0, last_balance=None))

    def test_projection_follows_the_recent_burn_rate(self):
        readings = [(0, 10.0), (30, 20.0), (60, 30.0)]
        self.assertAlmostEqual(guard.projected(readings, 30.0, 90), 60.0)
        self.assertEqual(guard.projected(readings[-1:], 30.0, 90), 30.0)


if __name__ == "__main__":
    unittest.main()
