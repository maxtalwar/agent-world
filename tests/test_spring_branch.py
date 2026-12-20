from pathlib import Path
import tempfile
import unittest

from agent_world.cli import build_parser, _resolve_new_run
from agent_world.interface import build_observation
from agent_world.persistence import IncrementalRunWriter, load_run_checkpoint
from agent_world.spring import branch, PARENT, PLOT

SOURCE = Path(__file__).resolve().parents[1] / "runs/managed" / PARENT / "seed-41/run-checkpoint.pkl"


class SpringBranchTests(unittest.TestCase):
    def args(self, condition):
        return build_parser().parse_args([
            "run", "--recipe", "participant-v9", "--brain", "codex", "--model", "gpt-6.3-astra",
            "--seed", "41", "--ticks", "120", "--max-workers", "10", "--spring-condition", condition,
        ])

    def test_reject_benchmark_or_untrusted_input(self):
        args = self.args("ordinary")
        args.benchmark_protocol = args.recipe
        with self.assertRaisesRegex(ValueError, "diagnostic"):
            _resolve_new_run(args)
        with self.assertRaisesRegex(ValueError, "trusted"):
            branch(Path(__file__), "ordinary", None, None)

    @unittest.skipUnless(SOURCE.exists(), "requires retained seed 41 evidence")
    def test_branch_fidelity_and_recovery(self):
        original, _ = load_run_checkpoint(SOURCE)
        for condition in ("ordinary", "crop-loss"):
            engine, _, _ = branch(SOURCE, condition, *_resolve_new_run(self.args(condition)))
            self.assertEqual(original.rng.getstate(), engine.rng.getstate())
            changes = {a for a in engine.state.agents if
                       build_observation(engine.state, a) != build_observation(original.state, a)}
            if condition == "ordinary":
                self.assertEqual(changes, set())
                self.assertEqual(engine.snapshot(), original.snapshot())
                continue
            self.assertEqual(changes, {"agent-4", "agent-6", "agent-9"})
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                path = root / "run-checkpoint.pkl"
                IncrementalRunWriter(root / "run.jsonl", root / "run-snapshot.json",
                                     checkpoint_path=path).flush(engine)
                restored, _ = load_run_checkpoint(path)
                for a in engine.state.agents:
                    self.assertEqual(build_observation(engine.state, a), build_observation(restored.state, a))
                tile = restored.state.tile_at(restored.state.structures[PLOT].position)
                for _ in range(10):
                    self.assertEqual(tile.resources["food"], 0)
                    restored.tick({})
                self.assertGreater(tile.resources["food"], 0)
