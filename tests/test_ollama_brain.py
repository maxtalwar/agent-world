import unittest

from agent_world.brain_factory import BrainSpec
from agent_world.decision_contract import AGENT_DECISION_SCHEMA
from agent_world.ollama_brain import OllamaBrain
from agent_world.usage import summarize_usd_cost


class OllamaBrainTests(unittest.TestCase):
    def test_defaults_to_the_local_server_and_labels_calls_local(self):
        brain = OllamaBrain(model="gemma4:26b", reasoning_effort="low")
        self.assertEqual(brain.base_url, "http://127.0.0.1:11434/v1")
        self.assertEqual((brain.provider_id, brain.billing), ("ollama", "local"))

    def test_payload_uses_ollama_reasoning_switch_not_openrouter_fields(self):
        payload = OllamaBrain(model="gemma4:26b", reasoning_effort="low")._chat_payload("static", "{}")
        self.assertEqual(payload["reasoning_effort"], "low")
        for field in ("reasoning", "usage", "provider"):  # OpenRouter-only fields
            self.assertNotIn(field, payload)
        self.assertEqual(payload["response_format"]["type"], "json_schema")
        self.assertEqual(payload["response_format"]["json_schema"]["schema"], AGENT_DECISION_SCHEMA)

    def test_brain_spec_and_zero_cost(self):
        spec = BrainSpec.resolve("ollama", model="qwen4:35b-a3b", reasoning_effort="low", max_workers=1)
        self.assertEqual((spec.provider, spec.billing_mode), ("ollama", "local"))
        cost = summarize_usd_cost([{"model": "gemma4:26b", "prompt_tokens": 1000, "completion_tokens": 10}])
        self.assertTrue(cost["available"])
        self.assertEqual(cost["cost_usd"]["total"], 0)


if __name__ == "__main__":
    unittest.main()
