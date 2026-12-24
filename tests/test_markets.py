import json
import pickle
import unittest
from collections import Counter
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

from agent_world.brain_factory import BrainSpec, create_brains
from agent_world.cli import _resolve_new_run, build_parser
from agent_world.interface import build_dynamic_observation, build_observation, build_static_context
from agent_world.managed_runs import build_cell_command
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

    def test_matched_reservation_worlds(self):
        def config(label):
            root = Path(__file__).resolve().parents[1] / "configs/run-configs"
            obj = json.loads((root / f"markets-{label}.example.json").read_text())
            command = build_cell_command(obj, 11, Path("/dry-run"))
            args = build_parser().parse_args(command[3:])
            cfg, _ = _resolve_new_run(args)
            self.assertEqual(args.agents, 10)
            return cfg

        control = config("b2d")
        b3, regional = config("b3"), config("b3b")
        self.assertEqual(b3, replace(control, supply_commitments=True))
        self.assertEqual(regional, replace(b3, regional_sites=True))
        with self.assertRaises(ValueError):
            replace(regional, productive_sites=False)
        for size in (16, 32):
            def create(cfg):
                return WorldEngine.create(replace(cfg, width=size, height=size),
                                          [str(i) for i in range(10)]).state

            a, b = create(b3), create(regional)
            self.assertEqual(a.agents, b.agents)
            self.assertEqual(a.structures, b.structures)
            def totals(state):
                tiles = [t for row in state.tiles for t in row]
                return (sum((t.resources for t in tiles), Counter()),
                        Counter(t.site_bonus for t in tiles), [t.terrain for t in tiles])

            self.assertEqual(totals(a), totals(b))
            self.assertEqual(build_static_context(build_observation(a, "agent-1")["world"]),
                             build_static_context(build_observation(b, "agent-1")["world"]))
            for y, row in enumerate(b.tiles):
                for x, tile in enumerate(row):
                    if "stone" in tile.site_bonus:
                        self.assertTrue(x >= size // 2 and y < size // 2)
                    if "wood" in tile.site_bonus:
                        self.assertTrue(x < size // 2 and y < size // 2)
                    if "farm" in tile.site_bonus or "fiber" in tile.site_bonus:
                        self.assertTrue(x >= size // 2 and y >= size // 2)
                    if tile.terrain == "water" and tile.resources["food"] > 1:
                        self.assertTrue(x < size // 2 and y >= size // 2)
            self.assertTrue(any(t.terrain == "water" and t.resources["food"] > 1
                                for row in b.tiles for t in row))

    def test_reserve_before_mining_then_deliver_at_order(self):
        self.start(productive_sites=True, regional_sites=True, supply_commitments=True,
                   physical_contracts=True, local_contracts=True)
        self.b.position = Position(12, 4)
        self.b.inventory.clear()
        self.post(lots=1)
        self.assertEqual(self.see(self.b)["open_trades"][0]["distance_to_stall"], 8)
        self.act(self.b, "reserve_order", trade_id="trade-1")
        self.assertEqual(self.see(self.b)["active_commitments"][0]["lots"], 1)
        self.act(self.b, "mine", resource="stone")
        self.assertGreater(self.b.inventory["stone"], 0)
        self.act(self.b, "deliver_order", commitment_id="supply-1")
        self.assertFalse(self.state.market_history)
        self.b.position = self.a.position
        self.act(self.b, "deliver_order", commitment_id="supply-1")
        self.assertEqual(self.state.market_history[0]["commitment_id"], "supply-1")
        self.assertEqual(self.b.inventory["wood"], 1)
        self.assertEqual(self.a.inventory["stone"], 1)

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

    def propose(self, target="open"):
        self.act(self.a, "propose_contract", counterparty=target, give={"wood": 1},
                 receive={"stone": 1}, collateral={"wood": 1}, deadline_tick=7)

    def test_remote_control_and_same_tile_settlement(self):
        for physical in (False, True):
            self.start(physical_contracts=physical, market_layout="central")
            self.b.position = Position(0, 0)
            self.propose()
            self.assertEqual(len(self.see(self.b)["known_contracts"]), 1)
            prompt = build_static_context(self.see(self.b)["world"])
            self.assertEqual("deliver_contract requires both parties" in prompt, physical)
            self.act(self.b, "accept_contract", contract_id="contract-1")
            contract = self.state.contracts["contract-1"]
            self.assertEqual(contract.status, "active")
            self.act(self.a, "deliver_contract", contract_id=contract.id)
            if physical:
                self.assertEqual(contract.status, "active")
                self.assertFalse(self.state.market_history)
                self.assertEqual(self.a.inventory, Counter(wood=3))
                self.assertEqual(self.b.inventory, Counter(stone=2, fiber=2))
                self.b.position = self.a.position
                self.act(self.a, "deliver_contract", contract_id=contract.id)
            self.assertEqual(contract.status, "settled")
            self.assertEqual(self.a.inventory, Counter(wood=3, stone=1))
            self.assertEqual(self.b.inventory, Counter(stone=2, fiber=2, wood=1))
            self.assertEqual(len(self.state.market_history), 1)

    def test_local_posting_stays_put_and_parties_keep_terms(self):
        for named in (False, True):
            self.start(physical_contracts=True, local_contracts=True)
            origin = self.a.position
            self.propose(self.b.id if named else "open")
            self.assertEqual(len(self.see(self.c)["known_contracts"]), int(not named))
            self.a.position = self.b.position = Position(0, 0)
            self.assertNotIn("contract-1", json.dumps(build_dynamic_observation(self.see(self.b))))
            self.act(self.b, "accept_contract", contract_id="contract-1")
            self.assertEqual(self.state.contracts["contract-1"].status, "proposed")
            self.assertEqual(self.b.inventory["stone"], 3)
            self.b.position = Position(origin.x + self.state.config.visible_radius, origin.y)
            obs = self.see(self.b)
            self.assertIn("posted_at", build_static_context(obs["world"]))
            self.assertEqual(obs["known_contracts"][0]["posted_at"], {"x": origin.x, "y": origin.y})
            self.act(self.b, "accept_contract", contract_id="contract-1")
            self.b.position = Position(15, 15)
            restored = pickle.loads(pickle.dumps(self.state))
            for party in (self.a, self.b):
                self.assertEqual(build_observation(restored, party.id)["known_contracts"][0]["status"], "active")
            self.assertFalse(self.see(self.c)["known_contracts"])

    def test_expiry_event_is_local(self):
        self.start(local_contracts=True, physical_contracts=True)
        self.b.position = Position(0, 0)
        self.propose()
        self.state.tick = 5
        self.engine._settle_due_contracts()
        self.assertIn("contract_expired", json.dumps(self.see(self.c)["recent_events"]))
        self.assertNotIn("contract-1", json.dumps(build_dynamic_observation(self.see(self.b))))

    def test_forfeiture_requires_physical_pickup(self):
        self.start(physical_contracts=True, market_layout="central")
        self.b.inventory = Counter(stone=1)
        self.propose()
        self.act(self.b, "accept_contract", contract_id="contract-1")
        self.b.position = Position(0, 0)
        self.state.tick = 7
        self.engine._settle_due_contracts()
        self.assertEqual(self.b.inventory, Counter(stone=1))
        pile = self.see(self.b)["payments_to_collect"][0]
        self.assertEqual(pile["payment_for"], "contract-1")
        self.act(self.c, "pick_up", pile_id=pile["id"])
        self.assertEqual(self.c.inventory["wood"], 0)
        self.b.position = self.a.position
        self.act(self.b, "pick_up", pile_id=pile["id"])
        self.assertEqual(self.b.inventory["wood"], 1)
