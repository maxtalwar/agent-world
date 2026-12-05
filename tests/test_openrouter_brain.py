from __future__ import annotations

from agent_world.decision_contract import AGENT_DECISION_SCHEMA

import os
import tempfile
import time
import unittest
from unittest.mock import patch

from agent_world.env import load_dotenv
from agent_world.interface import build_static_context
from agent_world.openrouter_brain import (
    OpenRouterBrain,
    OpenRouterHardDeadlineError,
    OpenRouterProviderError,
    OpenRouterQuotaError,
    OpenRouterRateLimitError,
    extract_chat_text,
)


class CapturingBrain(OpenRouterBrain):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.last_payload = None

    def _post_json_with_retries(self, path, payload):
        self.last_payload = payload
        return {
            "choices": [
                {
                    "message": {
                        "content": (
                            '{"intent":"wait","actions":[],"messages":[],'
                            '"memory_updates":[]}'
                        )
                    }
                }
            ]
        }


class QuotaBrain(OpenRouterBrain):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.calls = 0

    def _post_json(self, path, payload):
        self.calls += 1
        raise OpenRouterQuotaError("OpenRouter quota unavailable: insufficient_quota")


class CapturingChatBrain(OpenRouterBrain):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.last_path = None
        self.last_payload = None

    def _post_json_with_retries(self, path, payload):
        self.last_path = path
        self.last_payload = payload
        return {
            "choices": [{"message": {"content": '{"intent":"ok","actions":[],"messages":[],"memory_updates":[]}'}}],
            "usage": {
                "prompt_tokens": 3000,
                "completion_tokens": 500,
                "cost": 0.0042,
                "prompt_tokens_details": {"cached_tokens": 1800},
                "completion_tokens_details": {"reasoning_tokens": 350},
            },
        }


class MalformedOpenRouterBrain(OpenRouterBrain):
    def _post_json_with_retries(self, path, payload):
        return {
            "choices": [{"message": {"content": '{"intent":"move"'}}],
            "usage": {
                "prompt_tokens": 100,
                "completion_tokens": 10,
            },
        }


class MissingOutputOpenRouterBrain(OpenRouterBrain):
    def _post_json_with_retries(self, path, payload):
        return {
            "status": "incomplete",
            "choices": [],
            "usage": {
                "prompt_tokens": 100,
                "completion_tokens": 10,
            },
        }


class OpenRouterBrainTests(unittest.TestCase):
    def test_hard_deadline_closes_the_live_connection(self) -> None:
        class FakeSocket:
            def shutdown(self, _how):
                pass

            def settimeout(self, _timeout):
                return None

        class SlowResponse:
            status = 200

            def getheaders(self):
                return []

            def read1(self, _size):
                time.sleep(0.03)
                return b"{"

        class FakeConnection:
            def __init__(self):
                self.sock = FakeSocket()
                self.closed = False

            def connect(self):
                pass

            def request(self, *_args, **_kwargs):
                return None

            def getresponse(self):
                return SlowResponse()

            def close(self):
                self.closed = True

        brain = OpenRouterBrain(
            api_key="test",
            timeout_seconds=0.01,
            hard_deadline_grace_seconds=0.01,
            min_request_interval_seconds=0,
        )
        connection = FakeConnection()

        with patch.object(brain, "_open_connection", return_value=connection):
            started = time.monotonic()
            with self.assertRaises(OpenRouterHardDeadlineError):
                brain._post_json("/chat/completions", {})
            elapsed = time.monotonic() - started

        self.assertLess(elapsed, 0.15)
        self.assertTrue(connection.closed)

    def test_rate_limit_records_every_attempt_without_opening_quota_circuit(self) -> None:
        brain = OpenRouterBrain(
            api_key="test",
            max_retries=1,
            min_request_interval_seconds=0,
        )
        with patch.object(
            brain,
            "_post_json",
            side_effect=OpenRouterRateLimitError("429 busy", 0.01),
        ) as post, patch("agent_world.openrouter_brain.time.sleep"):
            decision = brain.decide({"tick": 9, "self": {"id": "agent-4"}})

        self.assertEqual(post.call_count, 2)
        self.assertTrue(decision.intent.startswith("OpenRouter provider unavailable:"))
        records = brain.runtime.provider_event_records()
        self.assertEqual([record["attempt"] for record in records], [1, 2])
        self.assertEqual({record["event_type"] for record in records}, {"rate_limit"})
        self.assertEqual({record["agent_id"] for record in records}, {"agent-4"})
        self.assertIsNone(brain.runtime.blocking_failure())

    def test_provider_error_is_retryable_by_the_shared_runner(self) -> None:
        brain = OpenRouterBrain(
            api_key="test",
            max_retries=0,
            min_request_interval_seconds=0,
        )
        with patch.object(
            brain,
            "_post_json",
            side_effect=OpenRouterProviderError("connection reset"),
        ) as post:
            first = brain.decide({"tick": 1, "self": {"id": "agent-1"}})
            second = brain.decide({"tick": 1, "self": {"id": "agent-1"}})

        self.assertEqual(post.call_count, 2)
        self.assertEqual(first.intent, second.intent)
        self.assertEqual(
            brain.runtime.provider_event_summary(), {"provider_error": 2}
        )
        self.assertIsNone(brain.runtime.blocking_failure())

    def test_dotenv_loader_sets_missing_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, ".env")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("AGENT_WORLD_TEST_ENV=loaded\n")
            os.environ.pop("AGENT_WORLD_TEST_ENV", None)
            load_dotenv(path)
            self.assertEqual(os.environ["AGENT_WORLD_TEST_ENV"], "loaded")

    def test_openrouter_brain_requires_key(self) -> None:
        old_openrouter_key = os.environ.pop("OPENROUTER_API_KEY", None)
        old_legacy_key = os.environ.pop("OPENAI_API_KEY", None)
        try:
            with self.assertRaises(ValueError):
                OpenRouterBrain()
        finally:
            if old_openrouter_key is not None:
                os.environ["OPENROUTER_API_KEY"] = old_openrouter_key
            if old_legacy_key is not None:
                os.environ["OPENAI_API_KEY"] = old_legacy_key

    def test_reasoning_effort_is_sent_in_response_payload(self) -> None:
        brain = CapturingBrain(
            api_key="test-key",
            reasoning_effort="high",
            min_request_interval_seconds=0,
        )
        decision = brain.decide({"tick": 0, "valid_actions": []})

        self.assertEqual(decision.intent, "wait")
        self.assertEqual(brain.last_payload["reasoning"], {"effort": "high"})

    def test_usage_records_end_to_end_request_duration(self) -> None:
        brain = CapturingChatBrain(
            api_key="test-key",
            min_request_interval_seconds=0,
        )

        with patch("agent_world.openrouter_brain.time.monotonic", side_effect=[10.0, 12.25]):
            brain.decide({"tick": 3, "self": {"id": "agent-1"}})

        record = brain.runtime.usage_records()[0]
        self.assertEqual(record["duration_seconds"], 2.25)

    def test_malformed_model_output_is_preserved_with_failure_metadata(self) -> None:
        brain = MalformedOpenRouterBrain(
            api_key="test-key",
            min_request_interval_seconds=0,
        )
        decision = brain.decide({"tick": 4, "self": {"id": "agent-1"}})

        self.assertEqual(decision.actions, [{"type": "wait"}])
        self.assertTrue(
            decision.intent.startswith("OpenRouter model output contract failed:")
        )
        record = brain.runtime.usage_records()[0]
        self.assertEqual(record["decision_failure_origin"], "model_output")
        self.assertEqual(record["failed_raw_response"], '{"intent":"move"')
        self.assertEqual(len(record["failed_raw_response_sha256"]), 64)

    def test_contract_valid_output_rejected_by_adapter_is_harness_failure(self) -> None:
        brain = CapturingChatBrain(
            api_key="test-key",
            base_url="https://openrouter.ai/api/v1",
            min_request_interval_seconds=0,
        )
        with patch(
            "agent_world.openrouter_brain.parse_agent_response",
            side_effect=ValueError("adapter regression"),
        ):
            decision = brain.decide({"tick": 4, "self": {"id": "agent-1"}})

        self.assertTrue(decision.intent.startswith("OpenRouter harness failed:"))
        record = brain.runtime.usage_records()[0]
        self.assertEqual(record["decision_failure_origin"], "harness")
        self.assertEqual(record["decision_contract_validation"], "valid")

    def test_payload_extraction_failure_preserves_provider_envelope(self) -> None:
        brain = MissingOutputOpenRouterBrain(
            api_key="test-key",
            min_request_interval_seconds=0,
        )
        decision = brain.decide({"tick": 4, "self": {"id": "agent-1"}})

        self.assertTrue(decision.intent.startswith("OpenRouter boundary failed:"))
        record = brain.runtime.usage_records()[0]
        self.assertEqual(record["decision_failure_origin"], "ambiguous_boundary")
        self.assertEqual(record["decision_contract_validation"], "not_tested")
        self.assertIn('"status":"incomplete"', record["failed_raw_provider_envelope"])

    def test_default_max_output_tokens_allow_medium_reasoning_headroom(self) -> None:
        old_value = os.environ.pop("OPENROUTER_MAX_OUTPUT_TOKENS", None)
        try:
            brain = CapturingBrain(api_key="test-key", min_request_interval_seconds=0)
            brain.decide({"tick": 0, "valid_actions": []})
            self.assertEqual(brain.last_payload["max_tokens"], 5000)
        finally:
            if old_value is not None:
                os.environ["OPENROUTER_MAX_OUTPUT_TOKENS"] = old_value

    def test_openrouter_base_url_uses_chat_completions(self) -> None:
        brain = CapturingChatBrain(
            api_key="test-key",
            base_url="https://openrouter.ai/api/v1",
            model="z-ai/glm-5.2",
            reasoning_effort="high",
            min_request_interval_seconds=0,
        )
        decision = brain.decide({"tick": 0, "valid_actions": []})

        self.assertEqual(brain.api_style, "chat")
        self.assertEqual(brain.last_path, "/chat/completions")
        self.assertEqual(brain.last_payload["model"], "z-ai/glm-5.2")
        self.assertEqual(brain.last_payload["messages"][0]["role"], "system")
        self.assertEqual(brain.last_payload["messages"][1]["role"], "user")
        self.assertEqual(brain.last_payload["response_format"]["type"], "json_schema")
        self.assertEqual(brain.last_payload["response_format"]["json_schema"]["schema"], AGENT_DECISION_SCHEMA)
        self.assertEqual(brain.last_payload["reasoning"], {"effort": "high"})
        self.assertIn("max_tokens", brain.last_payload)
        self.assertNotIn("input", brain.last_payload)
        self.assertEqual(decision.intent, "ok")

    def test_chat_payload_requests_usage_and_records_costs(self) -> None:
        brain = CapturingChatBrain(
            api_key="test-key",
            base_url="https://openrouter.ai/api/v1",
            model="z-ai/glm-5.2",
            min_request_interval_seconds=0,
        )
        brain.decide({"tick": 0, "valid_actions": []})

        self.assertEqual(brain.last_payload["usage"], {"include": True})
        records = brain.runtime.usage_records()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["prompt_tokens"], 3000)
        self.assertEqual(records[0]["cached_tokens"], 1800)
        self.assertEqual(records[0]["reasoning_tokens"], 350)
        self.assertAlmostEqual(records[0]["cost"], 0.0042)
        self.assertEqual(records[0]["api_style"], "chat")
        self.assertEqual(records[0]["tick"], 0)
        self.assertEqual(len(records[0]["static_prompt_sha256"]), 64)
        self.assertEqual(len(records[0]["request_sha256"]), 64)

    def test_objective_treatments_are_explicit_and_distinct(self) -> None:
        neutral = build_static_context({"objective_mode": "neutral"})
        collective = build_static_context({"objective_mode": "collective"})
        individual = build_static_context({"objective_mode": "individual"})

        self.assertIn("No external score is specified", neutral)
        self.assertIn("all living agents", collective)
        self.assertIn("retained resources", individual)
        self.assertEqual(len({neutral, collective, individual}), 3)

    def test_chat_payload_pins_openrouter_providers_when_configured(self) -> None:
        os.environ["OPENROUTER_PROVIDER_ORDER"] = "Z.AI, Alibaba"
        try:
            brain = CapturingChatBrain(
                api_key="test-key",
                base_url="https://openrouter.ai/api/v1",
                min_request_interval_seconds=0,
            )
            brain.decide({"tick": 0, "valid_actions": []})
            self.assertEqual(brain.last_payload["provider"], {"order": ["Z.AI", "Alibaba"], "allow_fallbacks": True,
                                                            "require_parameters": True})
        finally:
            del os.environ["OPENROUTER_PROVIDER_ORDER"]

    def test_extract_chat_text_reads_message_content(self) -> None:
        text = extract_chat_text({"choices": [{"message": {"content": '{"intent":"x"}'}}]})
        self.assertIn('"intent"', text)

    def test_defaults_to_openrouter_glm_and_chat(self) -> None:
        saved = {
            key: os.environ.pop(key, None)
            for key in ("OPENROUTER_BASE_URL", "OPENROUTER_MODEL")
        }
        try:
            brain = OpenRouterBrain(api_key="test-key", min_request_interval_seconds=0)
            self.assertEqual(brain.api_style, "chat")
            self.assertEqual(brain.base_url, "https://openrouter.ai/api/v1")
            self.assertEqual(brain.model, "z-ai/glm-5.2")
        finally:
            for key, value in saved.items():
                if value is not None:
                    os.environ[key] = value

    def test_insufficient_quota_is_not_retried_and_opens_circuit(self) -> None:
        brain = QuotaBrain(
            api_key="test-key",
            max_retries=4,
            min_request_interval_seconds=0,
        )

        first_decision = brain.decide({"tick": 0, "valid_actions": []})
        second_decision = brain.decide({"tick": 1, "valid_actions": []})

        self.assertEqual(brain.calls, 1)
        self.assertEqual(first_decision.intent, "OpenRouter quota unavailable: insufficient_quota")
        self.assertEqual(second_decision.intent, "OpenRouter quota unavailable: insufficient_quota")
        self.assertEqual(first_decision.actions, [{"type": "wait"}])


if __name__ == "__main__":
    unittest.main()


class EmptyThenAnswerBrain(CapturingChatBrain):
    def __init__(self, *args, empty_replies=1, **kwargs):
        super().__init__(*args, **kwargs)
        self.calls = 0
        self.empty_replies = empty_replies

    def _post_json_with_retries(self, path, payload):
        self.calls += 1
        if self.calls <= self.empty_replies:
            return {"choices": [{"message": {"content": "", "reasoning": "thinking"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
        return super()._post_json_with_retries(path, payload)


class EmptyAnswerRetryTests(unittest.TestCase):
    def test_empty_answer_is_retried_and_billed(self):
        records = []
        brain = EmptyThenAnswerBrain(api_key="k", min_request_interval_seconds=0)
        brain.runtime.record_usage = records.append
        decision = brain.decide({"tick": 0, "valid_actions": []})
        self.assertEqual((brain.calls, decision.intent, decision.failure_kind), (2, "ok", None))
        self.assertTrue(records[0]["empty_response_retried"])

    def test_gives_up_after_max_retries(self):
        brain = EmptyThenAnswerBrain(api_key="k", min_request_interval_seconds=0, max_retries=2, empty_replies=9)
        brain.runtime.record_usage = lambda record: None
        decision = brain.decide({"tick": 0, "valid_actions": []})
        self.assertEqual(brain.calls, 3)
        self.assertIsNotNone(decision.failure_kind)
