"""Opt-in production experiments. No providers or benchmark launches."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import pickle
import unittest

from agent_world.cli import _resolve_new_run, build_parser
from agent_world.interface import build_dynamic_observation, build_observation, build_static_context
from agent_world.managed_runs import build_cell_command
from agent_world.models import Position, Structure, WorldConfig
from agent_world.world import WorldEngine


def example():
    path = Path(__file__).resolve().parents[1] / "configs/run-configs/interdependence.example.json"
    command = build_cell_command(json.loads(path.read_text()), 11, Path("/dry-run"))
    args = build_parser().parse_args(command[3:])
    config, _ = _resolve_new_run(args)
    return config


class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.config = example()
        self.engine = WorldEngine.create(self.config, ["A", "B"])
        self.a, self.b = self.engine.state.agents.values()

    def test_independent_controls_and_neutral_start(self):
        self.assertEqual(self.config.objective_mode, "neutral")
        self.assertEqual(self.a.skills, self.b.skills)
        self.assertIsNone(self.a.specialty)
        self.assertEqual(self.a.inventory, self.b.inventory)
        for name in ("practice_returns", "productive_sites", "recurring_inputs"):
            with self.assertRaises(ValueError):
                WorldConfig(**{name: True})
            with self.assertRaises(ValueError):
                replace(self.config, **{name: "false"})
            config = WorldConfig(economy_mode="organic", **{name: True})
            self.assertTrue(WorldEngine.create(config).snapshot()["config"][name])
            self.assertNotIn(name, WorldEngine.create().snapshot()["config"])

    def test_sites_conserve_stocks_and_report_only_in_sight(self):
        for size in (16, 32):
            config = replace(self.config, width=size, height=size)
            def stocks(enabled):
                state = WorldEngine.create(replace(config, productive_sites=enabled)).state
                return sum((tile.resources for row in state.tiles for tile in row), Counter())
            self.assertEqual(stocks(False), stocks(True))
        self.a.position = Position(8, 8)
        obs = build_observation(self.engine.state, self.a.id)
        dynamic = build_dynamic_observation(obs)
        sites = {tuple(t["p"]): t["site_bonus"] for t in dynamic["local_map"] if "site_bonus" in t}
        self.assertEqual(sites[8, 8], ["farm"])
        self.assertEqual(sites[7, 8], ["wood"])
        self.assertNotIn((12, 6), sites)
        rules = build_static_context(obs["world"])
        for key in ("water_collection", "upkeep_cycle", "site_bonus"):
            self.assertIn(key, rules)

    def test_practice_is_separate_and_success_only(self):
        self.a.position = Position(8, 8)
        for _ in range(6):
            self.a.inventory.clear()
            self.engine._action_work(self.a, {"type": "gather", "resource": "water"}, 4)
        self.assertEqual(self.a.skills["water_collection"], 7)
        self.assertEqual(self.a.skills["foraging"], 1)
        self.assertEqual(self.a.skills["fiber_gathering"], 1)
        self.engine._action_work(self.a, {"type": "gather", "resource": "fiber"}, 4)
        self.assertEqual(self.engine.state.events[-1].type, "invalid_action")
        self.assertEqual(self.a.skills["fiber_gathering"], 1)
        for level, bonus in ((1, 0), (4, 1), (7, 1), (10, 2), (80, 2)):
            self.a.skills["woodcraft"] = level
            self.assertEqual(self.engine._skill_modifiers(self.a, "woodcraft")[0], bonus)

    def test_tool_complements_practice_without_bypassing_load_or_wear(self):
        self.a.position = Position(7, 8)
        self.a.inventory = Counter(tool=1)
        self.a.skills["woodcraft"] = 10
        self.engine._action_equip(self.a, {"item": "tool"}, 4)
        self.assertEqual(self.a.equipment_durability["tool"], 12)
        self.a.equipment_durability["tool"] = 1
        tile = self.engine.state.tile_at(self.a.position)
        before = tile.resources["wood"]
        self.engine._action_work(self.a, {"type": "chop", "quantity": 1}, 4)
        self.assertEqual(self.a.inventory, Counter(wood=4))
        self.assertEqual(tile.resources["wood"], before - 4)
        self.assertNotIn("tool", self.a.equipped)

    def test_workshop_saves_one_ap_only_with_practice(self):
        self.a.position = Position(8, 8)
        shop = Structure("shop", "workshop", self.a.position, self.a.id)
        self.engine.state.structures[shop.id] = shop
        self.engine.state.tile_at(shop.position).structure_ids.append(shop.id)
        for skill, spare in ((1, 2), (4, 3)):
            self.a.skills["crafting"] = skill
            self.a.inventory = Counter(wood=1, stone=1, fiber=1)
            self.assertEqual(self.engine._action_craft(self.a, {"recipe": "tool"}, 4), spare)
            self.assertEqual(self.a.inventory, Counter(tool=1))

    def test_missed_bill_survives_resume_and_rotates_on_payment_only(self):
        self.a.position = Position(8, 9)
        self.a.inventory = Counter(wood=2, fiber=2)
        self.engine._action_build(self.a, {"structure": "farm_plot"}, 4)
        state = self.engine.state
        farm = state.structures["structure-1"]
        self.assertEqual(farm.public_summary()["next_upkeep_tick"], 12)
        state.tick = 12
        self.engine._apply_structure_upkeep()
        self.assertFalse(farm.active)
        clone = pickle.loads(pickle.dumps(self.engine))
        for engine in (clone, self.engine):
            agent = engine.state.agents[self.a.id]
            agent.inventory = Counter(fiber=1, wood=1)
            for item in ("wood", "fiber"):
                engine._action_maintain_structure(agent, {"structure_id": farm.id, "items": {item: 1}}, 4)
                self.assertEqual(engine.state.structures[farm.id].active, item == "fiber")
            engine.state.tick += 10
            engine._apply_structure_upkeep()
            self.assertEqual(engine.state.events[-1].data["upkeep"], {"wood": 1})
        self.assertEqual(farm.upkeep, Counter(fiber=1))
        self.assertEqual(self.engine.snapshot(), clone.snapshot())

    def test_dividing_work_saves_ap_after_travel_and_listing(self):
        # Compare identical starts, skills and endpoints on the actual map.
        # Both reach (8,8) with at least two wood and one stone each.
        def trip(divide):
            engine = WorldEngine.create(self.config, ["A", "B"])
            a, b = engine.state.agents.values()
            a.position, b.position = Position(7, 8), Position(7, 9)
            a.skills["woodcraft"] = 4
            a.inventory.clear()
            b.inventory.clear()
            spent = 0

            def act(agent, kind, **params):
                nonlocal spent
                left = engine._dispatch_action(agent, dict(type=kind, **params), 4)
                self.assertEqual(engine.state.events[-1].type, kind)
                spent += 4 - left

            if divide:
                act(a, "chop", quantity=2)
                act(b, "mine", resource="stone", quantity=1)
            else:
                # Rich sites yield extra stock. Allow either plan to keep its surplus.
                act(a, "chop", quantity=1)
                act(a, "move", direction="south")
                act(a, "mine", resource="stone", quantity=1)
                act(b, "mine", resource="stone", quantity=1)
                act(b, "move", direction="north")
                act(b, "chop", quantity=1)
            act(a, "move", direction="east")
            if not divide:
                act(a, "move", direction="north")
            act(b, "move", direction="east")
            if divide:
                act(b, "move", direction="north")
                act(a, "offer_trade", to="any", give={"wood": 2}, receive={"stone": 1})
                act(b, "accept_trade", trade_id="trade-1")
            for worker in (a, b):
                self.assertEqual(worker.position, Position(8, 8))
                self.assertGreaterEqual(worker.inventory["wood"], 2)
                self.assertGreaterEqual(worker.inventory["stone"], 1)
            return spent

        self.assertEqual(trip(True), 8)
        self.assertEqual(trip(False), 16)

    def test_solo_feasibility(self):
        """One known seed-11 route with ordinary costs, spoilage, storms and winter."""
        engine = WorldEngine.create(self.config, ["Solo"])
        agent = engine.state.agents["agent-1"]
        actions = {
            "eat": dict(type="consume", item="food"), "drink": dict(type="consume", item="water"),
            "chop": dict(type="chop", resource="wood", quantity=2),
            "mine": dict(type="mine", resource="stone", quantity=2),
            "plot": dict(type="build", structure="farm_plot"),
            "shelter": dict(type="build", structure="shelter"),
            "supply": dict(type="contribute", structure="shelter", items=dict(wood=8, fiber=3, stone=2)),
        }
        for direction in ("north", "east", "south", "west"):
            actions[direction] = dict(type="move", direction=direction)
        for resource in ("fiber", "water"):
            actions[resource] = dict(type="gather", resource=resource)
        for index, site in enumerate(("plot", "shelter"), 1):
            for item in ("fiber", "wood", "stone"):
                actions[f"{site}-{item}"] = dict(type="maintain_structure", structure_id=f"structure-{index}",
                                                 items={item: 1})
        opening = [
            "eat drink north fiber",
            "north chop",
            "east fiber wait",
            "east plot wait",
            "water harvest wait",
            "eat drink wait wait",
            "west chop",
            "east shelter",
            "wait wait wait wait",
            "harvest wait wait",
            "eat drink south fiber",
            "fiber north plot-fiber water",
            "south west",
            "mine wait",
            "east north supply wait",
            "harvest eat drink",
            "south wait south east",
            "fiber fiber west north",
            "north supply plot-fiber water",
            "wait drink wait wait",
            "harvest eat wait",
            "west chop",
            "east supply wait wait",
            "west chop",
            "east supply plot-wood wait",
            "shelter-fiber water drink wait",
            "harvest eat wait",
            "plot-wood shelter-wood wait wait",
            "south west",
            "mine wait",
            "east north plot-stone plot-stone",
            "harvest eat drink",
            "north fiber north fiber",
            "south south plot-fiber plot-fiber",
            "plot-fiber shelter-fiber water wait",
            "eat drink wait wait",
        ]
        route = dict(enumerate(opening))
        route.update({43: "west chop", 44: "east plot-wood shelter-wood shelter-wood", 45: "wait wait wait wait",
                      62: "north north west west", 63: "fiber east east south",
                      64: "south shelter-fiber plot-fiber wait"})
        for tick in range(120):
            if tick in route:
                plan = route[tick].split()
            else:
                plan = []
                if agent.needs.water <= 10:
                    plan.extend(["drink"] if agent.inventory["water"] else ["water", "drink"])
                if agent.needs.food <= 14:
                    if agent.inventory["food"]:
                        plan.append("eat")
                    elif len(plan) <= 1:
                        plan.extend(["harvest", "eat"])
                plan.extend(["wait"] * (4 - len(plan) - plan.count("harvest")))
            events = engine.tick({agent.id: {"actions": [actions.get(k, {"type": k}) for k in plan]}})
            self.assertFalse([e.message for e in events if e.type == "invalid_action"], tick)
        self.assertTrue(agent.alive)
        self.assertEqual(len(engine.state.structures), 2)
        self.assertTrue(all(s.active and s.is_complete for s in engine.state.structures.values()))
