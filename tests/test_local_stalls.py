import unittest
from collections import Counter

from agent_world.interface import build_dynamic_observation, build_observation, build_static_context
from agent_world.models import Position, WorldConfig
from agent_world.world import WorldEngine


class LocalStallsTest(unittest.TestCase):
    def setUp(self):
        config = WorldConfig(economy_mode="organic", local_stalls=True, trade_notice_radius=8)
        self.engine = WorldEngine.create(config, ["Seller", "Buyer", "Other"])
        self.state = self.engine.state
        self.seller, self.buyer, self.other = self.state.agents.values()
        self.site = Position(3, 3)
        for agent in self.state.agents.values():
            agent.position = self.site
        self.seller.inventory = Counter(food=2)
        self.buyer.inventory = Counter(wood=2)
        self.other.inventory = Counter(wood=1)

    def offer(self, to="any"):
        self.engine._action_offer_trade(self.seller, {
            "type": "offer_trade", "to": to, "give": {"food": 1}, "receive": {"wood": 1}, "lots": 2,
        }, 4)

    def buy(self, agent):
        self.engine._action_accept_trade(agent, {"type": "accept_trade", "trade_id": "trade-1"}, 4)
        return self.state.events[-1].type

    def observe(self, agent):
        return build_dynamic_observation(build_observation(self.state, agent.id))

    def test_absent_seller_and_physical_collection(self):
        self.offer()
        self.seller.position = Position(14, 14)
        self.assertEqual(self.buy(self.buyer), "accept_trade")
        self.assertEqual(self.buyer.inventory, Counter(food=1, wood=1))
        self.assertFalse(self.seller.inventory["wood"])
        payment, = self.observe(self.seller)["payments_to_collect"]
        self.assertEqual(payment["position"], {"x": 3, "y": 3})
        self.assertEqual(payment["payment_for"], "trade-1")
        self.assertNotIn("payments_to_collect", self.observe(self.buyer))
        pickup = {"type": "pick_up", "pile_id": payment["id"]}
        for actor in (self.buyer, self.seller):
            self.engine._action_pick_up(actor, pickup, 4)
            self.assertEqual(self.state.events[-1].type, "invalid_action")
        self.engine._create_item_pile("wood", 1, self.site)
        self.engine._action_pick_up(self.buyer, {"type": "pick_up", "item": "wood"}, 4)
        self.assertEqual(self.buyer.inventory["wood"], 2)
        self.seller.position = self.site
        self.engine._action_pick_up(self.seller, pickup, 4)
        self.assertEqual(self.seller.inventory["wood"], 1)
        self.assertNotIn(payment["id"], self.state.item_piles)
        self.assertEqual(self.buy(self.other), "accept_trade")
        self.assertEqual(self.seller.inventory["wood"], 2)
        self.assertEqual(self.buy(self.buyer), "contention_failure")
        self.assertEqual(len(self.state.market_history), 2)

    def test_capacity_expiration_and_death(self):
        self.offer()
        self.seller.carry_capacity = 0
        self.buyer.carry_capacity = 0
        self.assertGreater(self.observe(self.buyer)["open_trades"][0]["extra_space_needed"], 0)
        self.assertEqual(self.buy(self.buyer), "invalid_action")
        self.assertFalse(self.state.item_piles)
        self.buyer.carry_capacity = 10
        self.assertEqual(self.buy(self.buyer), "accept_trade")
        self.state.tick = 5
        self.engine._expire_trades()
        self.assertEqual(Counter(p.item for p in self.state.item_piles.values()), Counter(food=1, wood=1))
        self.seller.health = 0
        self.engine._apply_survival()
        self.assertFalse(self.seller.alive)
        self.assertFalse(any(p.payment_for for p in self.state.item_piles.values()))

    def test_notices_do_not_expand_sight_or_settlement(self):
        self.offer()
        self.buyer.position = Position(11, 3)
        self.other.position = Position(3, 12)
        self.buyer.inventory.clear()
        obs = self.observe(self.buyer)
        self.assertFalse(obs.get("nearby_agents"))
        self.assertEqual(obs["open_trades"][0]["distance_to_stall"], 8)
        self.assertEqual(obs["open_trades"][0]["missing_payment"], {"wood": 1})
        self.assertNotIn("open_trades", self.observe(self.other))
        self.buyer.inventory["wood"] = 1
        self.assertEqual(self.buy(self.buyer), "invalid_action")
        self.state.config.trade_notice_radius = 0
        self.assertNotIn("open_trades", self.observe(self.buyer))

    def test_direct_offer_and_instructions(self):
        self.offer(self.buyer.id)
        self.assertNotIn("open_trades", self.observe(self.other))
        self.assertEqual(self.buy(self.other), "invalid_action")
        rules = build_static_context(build_observation(self.state, self.buyer.id)["world"])
        self.assertIn("payments_to_collect", rules)
        self.assertNotIn("both parties must meet", rules)
        self.seller.alive = False
        self.assertEqual(self.buy(self.buyer), "invalid_action")

    def test_config(self):
        for options in (dict(local_stalls=True), dict(trade_notice_radius=3),
                        dict(economy_mode="organic", local_stalls="false"),
                        dict(economy_mode="organic", trade_notice_radius=-1)):
            with self.assertRaises(ValueError):
                WorldConfig(**options)
