import runpy
import unittest
from pathlib import Path


census = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/audit-v9-interdependence.py"))["census"]


def sale(tick, payer, provider):
    tx = dict(seller_id=provider, buyer_id=payer, give={"food": 2}, receive={"coin": 1})
    return dict(type="accept_trade", actor_id=payer, tick=tick, data={"transaction": tx})


def view(tick, actor, seller, public=True):
    offer = {"from_agent": seller, "public": public, "receive": {"coin": 1}}
    return dict(type="agent_observation", actor_id=actor, tick=tick,
                data={"observation": {"open_trades": [offer]}})


class InterdependenceAuditTests(unittest.TestCase):
    def test_round_trip_and_same_tick_do_not_establish_third_party_use(self):
        row = census([sale(0, "a", "b"), sale(0, "b", "c"), sale(1, "b", "a")])
        self.assertEqual(row["counts"]["worlds_coin_chain"], 0)
        self.assertFalse(row["counts"]["spot_chain_worlds_coin"])

    def test_private_order_and_public_order_have_different_reach(self):
        events = [sale(0, "a", "b"), view(1, "x", "c", False), view(1, "b", "a")]
        counts = census(events)["counts"]
        self.assertEqual(counts["later_saw_coin_ask"], 1)
        self.assertEqual(counts["later_saw_third_party_coin_ask"], 0)
        self.assertEqual(counts["later_public_third_party_any_distance"], 0)
        events.extend([view(2, "x", "c"), view(2, "b", "a"), sale(3, "b", "c")])
        row = census(events)
        self.assertEqual(row["chains"], [[0, "a", "b", 3, "c"]])
        self.assertEqual(row["counts"]["later_public_third_party_any_distance"], 1)
        self.assertEqual(row["counts"]["later_saw_third_party_coin_ask"], 0)
        self.assertEqual(row["counts"]["spot_chain_worlds_coin"], 1)
