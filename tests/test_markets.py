import json
import pickle
import unittest
from collections import Counter
from unittest.mock import Mock, patch

from agent_world.brain_factory import BrainSpec, create_brains

from agent_world.interface import build_observation, build_static_context
from agent_world.markets import load
from agent_world.models import Position, WorldConfig
from agent_world.world import WorldEngine


class MarketTests(unittest.TestCase):
    def start(self, **options):
        config = WorldConfig(economy_mode="organic", standing_orders=True, **options)
        self.engine = WorldEngine.create(config, ["A", "B", "C"])
        self.state = self.engine.state
        self.a, self.b, self.c = self.state.agents.values()
        self.site = self.state.structures.get("market-1")
        for agent in self.state.agents.values():
            agent.position = self.site.position if self.site else Position(8, 8)
            agent.inventory = Counter()
        self.a.inventory = Counter(wood=4)
        self.b.inventory = Counter(stone=3, fiber=2)

    def act(self, agent, kind, **options):
        self.engine._dispatch_action(agent, dict(type=kind, **options), 4)

    def post(self, **options):
        order = dict(side="buy", goods={"stone": 1}, payment={"wood": 1}, lots=3)
        if self.site:
            order["market_id"] = self.site.id
        self.act(self.a, "post_order", **(order | options))

    def see(self, agent):
        return build_observation(self.state, agent.id)

    def test_codex_schema_and_real_ticks(self):
        class OfflineBrain:
            def __init__(self, decision_schema, **kwargs):
                self.schema = decision_schema

        with patch("agent_world.brain_factory.CodexBrain", OfflineBrain):
            for enabled in (True, False):
                self.start(supply_commitments=enabled)
                brains = create_brains(self.engine, BrainSpec(type="codex", model="test"), Mock())
                schema = brains[self.a.id].schema
                names = schema["properties"]["actions"]["items"]["properties"]["type"]["enum"]
                self.assertIn("post_order", names)
                self.assertEqual("reserve_order" in names, enabled)
        self.engine.tick({self.a.id: {"actions": [
            dict(type="post_order", side="buy", payment={"wood": 1}, goods={"stone": 1})
        ]}})
        self.engine.tick({self.b.id: {"actions": [dict(type="accept_trade", trade_id="trade-1")]}})
        self.assertEqual(self.state.market_history[0]["seller_id"], self.b.id)

    def test_opt_in(self):
        with self.assertRaises(ValueError):
            WorldConfig(economy_mode="organic", supply_commitments=True)
        e = WorldEngine.create(WorldConfig(economy_mode="organic"), ["A"])
        obs = build_observation(e.state, "agent-1")
        self.assertNotIn("post_order", build_static_context(obs["world"]))
        self.assertNotIn("market_notes", obs)
        self.start()
        prompt = build_static_context(self.see(self.b)["world"])
        self.assertIn("post_order", prompt)
        self.assertNotIn("reserve_order", prompt)

    def test_funding_locality_partial_fills_and_expiry(self):
        self.start()
        self.post(lots=5)
        self.post(lots=-1)
        self.post(goods={"stone": 0})
        self.assertFalse(self.state.trades)
        self.post()
        self.assertEqual(self.a.inventory["wood"], 1)
        self.b.position = Position(0, 0)
        self.assertFalse(self.see(self.b)["open_trades"])
        self.b.position = Position(8, 2)
        self.assertEqual(self.see(self.b)["open_trades"][0]["goods"], {"stone": 1})
        self.act(self.b, "accept_trade", trade_id="trade-1")
        self.assertFalse(self.state.market_history)
        self.b.position = self.a.position
        self.act(self.b, "accept_trade", trade_id="trade-1", lots=2)
        self.assertEqual(self.b.inventory["wood"], 2)
        self.assertEqual(self.a.inventory["stone"], 2)
        self.state.tick = 20
        self.engine._expire_trades()
        self.engine._expire_trades()
        self.assertEqual(self.a.inventory["wood"], 2)

    def test_private_deals_do_not_enter_public_records(self):
        self.start()
        self.act(self.a, "offer_trade", to=self.b.id, give={"wood": 1}, receive={"stone": 1})
        self.act(self.b, "accept_trade", trade_id="trade-1")
        self.assertTrue(self.state.market_history)
        self.assertFalse(self.see(self.c)["market_history"])
        self.assertNotIn("trade-1", json.dumps(self.see(self.c)["recent_events"]))
        self.act(self.c, "inspect_market")
        self.assertEqual(self.see(self.c)["market_notes"][0]["sales_count"], 0)

    def test_secure_pickup_and_capacity(self):
        self.start(market_layout="central")
        self.post(goods={"stone": 301})
        self.assertFalse(self.state.trades)
        self.post(side="sell", goods={"wood": 1}, payment={"stone": 1}, lots=1)
        self.a.position = Position(0, 0)
        self.act(self.b, "accept_trade", trade_id="trade-1")
        pile = next(iter(self.state.item_piles))
        self.act(self.c, "pick_up", pile_id=pile)
        self.assertGreater(load(self.state, self.site)["reserved_weight"], 0)
        self.site.active = False
        self.a.position = self.site.position
        self.act(self.a, "pick_up", pile_id=pile)
        self.assertEqual(self.a.inventory["stone"], 1)
        self.assertEqual(load(self.state, self.site)["reserved_weight"], 0)

    def test_build_and_public_maintenance(self):
        self.start(build_markets=True)
        self.a.inventory = Counter(wood=8, stone=3, fiber=3)
        self.act(self.a, "build", structure="market")
        site = self.state.structures["structure-1"]
        self.assertTrue(site.is_complete and site.public_access)
        self.state.tick = site.last_upkeep_tick + 15
        self.engine._apply_structure_upkeep()
        self.assertFalse(site.active)
        self.c.inventory.update(wood=1)
        self.act(self.c, "maintain_structure", structure_id=site.id, items={"wood": 1})
        self.assertTrue(site.active)
        self.assertEqual(site.upkeep, {"stone": 1})

    def test_reserved_lots_survive_withdrawal_and_closure(self):
        self.start(market_layout="central", supply_commitments=True)
        self.post(collateral={"fiber": 1})
        self.b.inventory.clear()
        self.act(self.b, "reserve_order", trade_id="trade-1", lots=2)
        self.assertFalse(self.state.commitments)
        self.b.inventory.update(fiber=2)
        self.act(self.b, "reserve_order", trade_id="trade-1", lots=2)
        self.act(self.a, "reject_trade", trade_id="trade-1")
        self.assertEqual(self.a.inventory["wood"], 2)
        self.site.active = False
        self.b.inventory.update(stone=2)
        self.state.tick = 20
        self.act(self.b, "deliver_order", commitment_id="supply-1")
        self.engine._expire_trades()
        self.assertEqual(self.b.inventory, Counter(wood=2, fiber=2))
        self.assertEqual(self.a.inventory, Counter(wood=2, stone=2))
        self.assertEqual(self.state.commitments["supply-1"].status, "completed")

    def test_supplier_limit_and_death_void(self):
        self.start(supply_commitments=True)
        self.post(lots=4)
        for _ in range(4):
            self.act(self.b, "reserve_order", trade_id="trade-1")
        self.assertEqual(len(self.state.commitments), 3)
        self.assertEqual(self.state.trades["trade-1"].lots_remaining, 1)
        self.b.alive = False
        self.engine._expire_trades()
        self.assertEqual(self.a.inventory["wood"], 3)
        self.assertTrue(all(c.status == "void" for c in self.state.commitments.values()))

    def test_cancellation_and_default(self):
        self.start(supply_commitments=True)
        self.post(collateral={"fiber": 1})
        for _ in range(2):
            self.act(self.b, "reserve_order", trade_id="trade-1")
        self.act(self.a, "cancel_commitment", commitment_id="supply-1")
        self.act(self.c, "cancel_commitment", commitment_id="supply-1")
        self.assertEqual(self.state.commitments["supply-1"].status, "active")
        self.act(self.b, "cancel_commitment", commitment_id="supply-1")
        self.state.tick = 20
        self.engine._expire_trades()
        self.assertEqual(self.a.inventory, Counter(wood=4, fiber=1))
        self.assertEqual(self.b.inventory["fiber"], 1)
        self.act(self.c, "inspect_market", agent_id=self.b.id)
        records = self.see(self.c)["market_notes"][0]["supplier_records"]
        self.assertEqual(records[self.b.id], {"cancelled": 1, "defaulted": 1})

    def test_regional_records_stay_local_and_dated(self):
        self.start(market_layout="regional", width=32, height=32, geography_mode="dispersed")
        self.assertEqual(len(self.state.structures), 3)
        self.post()
        self.act(self.b, "accept_trade", trade_id="trade-1")
        self.act(self.c, "inspect_market", market_id=self.site.id, item="stone")
        self.assertEqual(self.see(self.c)["market_boards"][0]["volume"][0]["units"], 1)
        self.c.position = self.state.structures["market-2"].position
        self.state.tick += 1
        self.act(self.b, "accept_trade", trade_id="trade-1")
        obs = build_observation(pickle.loads(pickle.dumps(self.state)), self.c.id)
        self.assertFalse(obs["market_boards"][0]["volume"])
        self.assertEqual(obs["market_notes"][0]["as_of"], 0)
        self.assertEqual(obs["market_notes"][0]["sales_count"], 1)
        self.assertFalse(obs["open_trades"])
        json.dumps(self.engine.snapshot())
