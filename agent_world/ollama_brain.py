"""AgentBrain for open-weight models served locally by Ollama.

Ollama exposes the same OpenAI-compatible Chat Completions API that
``OpenRouterBrain`` speaks, so this connector reuses its prompt, parsing and
failure attribution. Only the endpoint, the reasoning switch and the provenance
labels differ: calls never leave the machine and cost nothing.
"""
from __future__ import annotations

import os
from typing import Any

from agent_world.decision_contract import AGENT_DECISION_SCHEMA
from agent_world.openrouter_brain import OpenRouterBrain

DEFAULT_BASE_URL = "http://127.0.0.1:11434/v1"


class OllamaBrain(OpenRouterBrain):
    provider_id = "ollama"
    provider_label = "Ollama"
    billing = "local"

    def __init__(self, model: str | None = None, **kwargs: Any):
        kwargs.setdefault("api_key", "ollama")
        kwargs.setdefault("base_url", os.environ.get("OLLAMA_BASE_URL", DEFAULT_BASE_URL))
        # One local GPU serves one request at a time; a queued call may wait a while.
        kwargs.setdefault("timeout_seconds", int(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "900")))
        kwargs.setdefault("min_request_interval_seconds", 0.0)
        kwargs.setdefault("max_retries", 2)
        super().__init__(model=model or os.environ.get("OLLAMA_MODEL", "gemma4:26b"), **kwargs)

    def _chat_payload(self, static_context: str, dynamic_json: str) -> dict[str, Any]:
        payload = super()._chat_payload(static_context, dynamic_json)
        payload.pop("usage", None)
        payload.pop("provider", None)
        payload.pop("reasoning", None)
        # Codex and Claude decode against this same contract natively; the local
        # model gets the same constraint so formatting is not scored as quality.
        payload["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": "agent_decision", "schema": AGENT_DECISION_SCHEMA, "strict": True},
        }
        # Ollama maps this to the model's own thinking switch; "none" turns it off.
        thinking = os.environ.get("OLLAMA_THINKING", "1") != "0"
        payload["reasoning_effort"] = (self.reasoning_effort or "low") if thinking else "none"
        return payload
