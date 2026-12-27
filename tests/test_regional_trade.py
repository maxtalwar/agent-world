"""Offline comparisons of the B3c, B3d and B3e managed designs."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import pickle
import unittest
from unittest.mock import patch

from agent_world.cli import _resolve_new_run, build_parser
from agent_world.interface import build_dynamic_observation, build_observation
from agent_world.managed_runs import build_cell_command, load_run_config
from agent_world.maps import REGIONAL_MATERIALS
from agent_world.models import Position
from agent_world.world import WorldEngine


def experiment(label):
    folder = Path(__file__).resolve().parents[1] / "configs/run-configs"
    spec = load_run_config(folder / f"markets-{label}.example.json")
    command = build_cell_command(spec, 11, Path("/dry-run"))
    args = build_parser().parse_args(command[3:])
    config, population = _resolve_new_run(args)
    engine = WorldEngine.create(config, [str(i) for i in range(args.agents)])
    bound = population.bind_assignments(
        engine, strategy=args.assignment_strategy or "ordered", seed=args.assignment_seed or 0
    )
    return engine, bound, args


class RegionalTradeTests(unittest.TestCase):
    def test_order_listing_and_reservation_use_same_boundary(self):
        control = experiment("b3")[0].state.config
        for label in ("b3c", "b3d"):
            for at_market in (True, False):
                engine, _, _ = experiment(label)
                state = engine.state
                if label == "b3c":
                    self.assertEqual(state.config, replace(control, trade_notice_radius=2))
                a, b = state.agents["agent-1"], state.agents["agent-2"]
                a.position = state.structures["market-1"].position
                order = dict(type="post_order", side="buy", goods={"wood": 1}, payment={"coin": 1})
                if at_market:
                    order["market_id"] = "market-1"
                engine._dispatch_action(a, order, 4)
                for distance in (3, 2):
                    b.position = a.position.shifted(distance, 0)
                    obs = build_observation(state, b.id)
                    self.assertEqual(obs["world"]["order_radius"], 2)
                    self.assertEqual(bool(obs["open_trades"]), distance == 2)
                    engine._dispatch_action(b, dict(type="reserve_order", trade_id="trade-1"), 4)
                    self.assertEqual(bool(state.commitments), distance == 2)

    def test_regional_stock_and_regrowth_budgets(self):
        base = experiment("b3b")[0].state.config
        strong = experiment("b3d")[0].state.config
        self.assertEqual(strong, replace(base, trade_notice_radius=2, concentrated_materials=True))
        with self.assertRaises(ValueError):
            replace(strong, regional_sites=False)
        for size in (16, 32):
            def tiles(cfg):
                state = WorldEngine.create(replace(cfg, width=size, height=size)).state
                return [t for row in state.tiles for t in row]

            before, after = tiles(base), tiles(strong)
            self.assertEqual(sum((t.resources for t in before), Counter()),
                             sum((t.resources for t in after), Counter()))
            for old, new in zip(before, after):
                self.assertEqual((old.terrain, old.site_bonus), (new.terrain, new.site_bonus))
                for item in ("food", "water"):
                    self.assertEqual(old.resources[item], new.resources[item])
                for item, count in old.resources.items():
                    if count:
                        self.assertGreater(new.resources[item], 0)
            for terrain, items in REGIONAL_MATERIALS.items():
                indices = [i for i, t in enumerate(after) if t.terrain == terrain]
                centers = [i for i in indices if after[i].material_regrowth > 1]
                self.assertEqual(len(centers), (len(indices) + 3) // 4)
                self.assertAlmostEqual(sum(after[i].material_regrowth for i in indices), len(indices))
                for item in items:
                    self.assertGreater(sum(after[i].resources[item] for i in centers),
                                       sum(before[i].resources[item] for i in centers))

    def test_actual_regrowth_and_local_information(self):
        engine = experiment("b3d")[0]
        state = engine.state
        positions = [Position(x, y) for y, row in enumerate(state.tiles)
                     for x, tile in enumerate(row) if tile.terrain == "forest"]
        high = next(p for p in positions if state.tile_at(p).material_regrowth > 1)
        low = next(p for p in positions if state.tile_at(p).material_regrowth < 1)
        for p in (high, low):
            state.tile_at(p).resources["wood"] = 0
        with patch.object(engine.rng, "random", return_value=state.config.forest_wood_regen):
            engine._regenerate_resources()
        self.assertEqual(state.tile_at(high).resources["wood"], 1)
        self.assertEqual(state.tile_at(low).resources["wood"], 0)
        state.agents["agent-1"].position = high
        restored = pickle.loads(pickle.dumps(state))
        obs = build_dynamic_observation(build_observation(restored, "agent-1"))
        self.assertTrue(any(t.get("material_regrowth", 1) > 1 for t in obs["local_map"]))

    def test_mixed_variants_keep_world_and_placement(self):
        for label in ("b3c", "b3d"):
            base, _, _ = experiment(label)
            engine, population, args = experiment("b3e-" + label)
            self.assertEqual(engine.state.config, base.state.config)
            self.assertEqual(engine.state.agents, base.state.agents)
            self.assertEqual((args.agents, args.ticks), (10, 120))
            brains = {k: v.brain for k, v in population.assignments(engine.state.agents).items()}
            self.assertEqual([k for k, v in brains.items() if v.type == "claude"], ["agent-8"])
            self.assertEqual(Counter((v.type, v.model, v.reasoning_effort) for v in brains.values()),
                             {("codex", "gpt-6.3-astra", "low"): 9, ("claude", "claude-opus-5-6", "low"): 1})
