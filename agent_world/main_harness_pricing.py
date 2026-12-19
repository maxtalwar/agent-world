"""Published main-harness API-equivalent rates, verified 2026-09-12 (Opus 5.5 added 2026-10-18).

Sources: https://platform.claude.com/docs/en/about-claude/pricing
https://developers.openai.com/api/docs/pricing
Existing xAI rates are retained in usage.py from its model-specific rate cards.
"""
from decimal import Decimal
VERIFIED_DATE = "2026-09-12"

def rates(input, cached, write, output):
    return dict(zip(("input", "cached_input", "cache_write", "output"),
                    map(lambda n: Decimal(str(n)), (input, cached, write, output))))

# Claude cache writes are priced at Anthropic's 1-hour rate (2x base input): the
# Claude CLI writes every prompt-cache entry with the 1-hour lifetime. Verified
# 2026-12-02 on CLI 2.1.263, 2.1.303, and 2.1.332 (every version the cataloged
# benchmarks used) with benchmark-identical flags, and in every local CLI
# transcript since 2.1.266 (no 5-minute writes at all). Claude rates checked
# against the Anthropic pricing page 2026-12-02.
RATES = {
    **{m: rates(5, .5, 10, 25) for m in ["claude-opus-5", "claude-opus-4-8",
        "claude-opus-4-7", "claude-opus-4-6", "claude-opus-4-5"]},
    **{m: rates(15, 1.5, 30, 75) for m in ["claude-opus-4-1", "claude-opus-4"]},
    **{m: rates(3, .3, 6, 15) for m in ["claude-sonnet-4-6", "claude-sonnet-4-5", "claude-sonnet-4"]},
    "claude-opus-5-5": rates(4, .2, 8, 20),
    "claude-sonnet-5": rates(2, .2, 4, 10),
    # Sonnet 5.5 cache hits are 0.05x input; Haiku 5.5 is the <=100K-token prompt tier.
    "claude-sonnet-5-5": rates(2, .1, 4, 10),
    "claude-haiku-5-5": rates(.1, .01, .2, .5),
    "claude-haiku-4-5": rates(1, .1, 2, 5),
    "claude-haiku-3-5": rates(.8, .08, 1.6, 4),
    **{m: rates(10, 1, 20, 50) for m in ["claude-fable-5", "claude-mythos-5"]},
    **{m: rates(10, .25, 20, 50) for m in ["claude-fable-5-1", "claude-mythos-5-1"]},
    "claude-fable-5-2": rates(8, .2, 16, 40),
    "gpt-5.6-sol": rates(4, .4, 5, 20),
    # Standard short-context (<=272K input) tier, verified 2026-10-19.
    "gpt-6.1-sol": rates(2, .1, 2, 10),
    # Checked against the OpenAI pricing page 2026-12-02.
    "gpt-6.2-sol": rates(2, .1, 2, 10),
    "gpt-6.1-terra": rates(1, .05, 1, 5),
    # Standard short-context (<=272K input) tier with the 30-minute cache write,
    # checked against the OpenAI pricing page 2026-12-19.
    "gpt-6.3-astra": rates(8, .4, 10, 40),
    # Checked against the OpenAI pricing page 2026-12-02.
    "gpt-6-luna": rates(.1, .01, .1, .5),
    "gpt-5.3-codex": rates(1.75, .175, 1.75, 14),
    # OpenRouter list prices from its own model listing, 2026-12-05 (OpenRouter bills these runs).
    "qwen/qwen4-35b-a3b": rates(.06, .003, .06, .36),
    "google/gemma-4-26b-a4b-it": rates(.0675, .0375, .0675, .225),
    # Open weights served on the owner's own GPU through Ollama: no per-token charge.
    **{m: rates(0, 0, 0, 0) for m in ["gemma4", "qwen4"]},
}
# No published API-equivalent price: never substitute the non-Spark Codex rate.
UNPRICED = {"gpt-5.3-codex-spark": "No published API-equivalent price."}
