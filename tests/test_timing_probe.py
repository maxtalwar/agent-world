import hashlib
import json
import unittest

from agent_world.interface import build_observation, build_dynamic_observation
from agent_world.timing_probe import evenly_spaced, prepared_observation, recorded_prompts
from tests.test_hidden_world import engine


class TimingProbeTests(unittest.TestCase):
    def test_evenly_spaced_sampling(self):
        self.assertEqual(evenly_spaced(list(range(10)), 3), [0, 3, 6])
        self.assertEqual(evenly_spaced([1, 2], 5), [1, 2])

    def test_recorded_prompts_pair_observation_and_prompt(self):
        events = [
            {"type": "agent_observation", "tick": 3, "actor_id": "agent-1",
             "data": {"format": "compact_dynamic_v2", "observation": {"x": 1}}},
            {"type": "agent_prompt", "tick": 3, "actor_id": "agent-1",
             "data": {"dynamic_sha256": "d", "static_context_sha256": "s"}},
            {"type": "agent_prompt", "tick": 4, "actor_id": "agent-2", "data": {}},
        ]
        self.assertEqual(recorded_prompts(events), [{"tick": 3, "agent_id": "agent-1", "observation": {"x": 1},
                                                     "dynamic_sha256": "d", "static_context_sha256": "s"}])

    def test_prepared_observation_reproduces_the_recorded_prompt_exactly(self):
        from agent_world.interface import build_static_context
        world = engine(hidden_world_mode="seeded-v3")
        dynamic = build_dynamic_observation(build_observation(world.state, "agent-1"))
        dynamic_json = json.dumps(dynamic, separators=(",", ":"), sort_keys=True)
        static = build_static_context(build_observation(world.state, "agent-1")["world"])
        prompt = {"tick": 0, "agent_id": "agent-1", "observation": dynamic,
                  "dynamic_sha256": hashlib.sha256(dynamic_json.encode()).hexdigest(),
                  "static_context_sha256": hashlib.sha256(static.encode()).hexdigest()}
        self.assertEqual(prepared_observation(world, prompt).dynamic_json, dynamic_json)
        with self.assertRaises(ValueError):
            prepared_observation(world, {**prompt, "dynamic_sha256": "0" * 64})


if __name__ == "__main__":
    unittest.main()
