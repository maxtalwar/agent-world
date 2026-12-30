## participant-v9

Capability rescoring: Final original-population health minus 10% of health lost during the last winter per original agent; minimum zero. Original trial identity retained (endpoint-winter-damage-v9). Three required seeds (11, 41, 73) at low effort.

| Model | Capability | Execution | Production | Cost/run | Mean time/decision |
|---|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 88.8 | 97.7 | 232.9 | $47.15 | 5.55s |
| Gemini Neon‡ | 81.2 | 95.9 | 234.2 | unavailable | 17.91s |
| Fable 5.2 | 71.3 | 94.5 | 169.5 | $60.06 | 5.27s |
| GPT-6.1 Sol | 65.1 | 95.1 | 183.6 | $12.35 | 8.45s |
| GPT-6.2 Sol | 60.3 | 95.4 | 175.7 | $14.16 | 8.93s |
| Opus 5.5 | 56.1 | 94.2 | 137.2 | $27.66 | 5.18s |
| Fable 5† | 13.1 | 87.6 | 141.4 | $82.81 | 12.79s |
| GPT-6.1 Terra | 10.0 | 84.5 | 159.2 | $4.53 | 4.91s |
| Sonnet 5.5 | 5.9 | 80.2 | 105.0 | $8.81 | 2.17s |
| Haiku 5.5 | 0.4 | 87.6 | 120.4 | $0.72 | 5.36s |
| Qwen 4 35B-A3B | 0.1 | 83.7 | 96.3 | $0.32 | 4.32s |
| GPT-6 Luna | 0.0 | 51.3 | 41.7 | $0.29 | 5.20s |

‡ Gemini Neon is provisional on seed 11 alone due to Google AI usage limits.

† Provisional: owner-approved two-seed result (seeds 11 and 41); seed 73 not run.

Claude costs price prompt-cache writes at Anthropic's 1-hour rate (2x input), because the Claude CLI writes every cache entry with the 1-hour lifetime (verified 2026-12-02 on CLI 2.1.263, 2.1.303, and 2.1.332).

Time per decision comes from a sequential timing check: 30 prompts recorded during each model's own benchmark, replayed one at a time with nothing else running, so it does not depend on how many calls the benchmark ran at once.

## participant-v8-revised

Costs here and in v9 include unique attempts from interrupted ticks. Here, time per decision includes those retries and excludes idle quota waits. V9 uses the separate timing check described above.

Capability rescoring: Final original-population health minus 10% of health lost during the last winter per original agent; minimum zero. Original trial identity retained (endpoint-winter-damage-v1).

Claude costs price prompt-cache writes at Anthropic's 1-hour rate (2x input), because the Claude CLI writes every cache entry with the 1-hour lifetime (verified 2026-12-02 on CLI 2.1.263, 2.1.303, and 2.1.332).

| Model | Capability | Execution | Production | Cost/run | Mean time/decision |
|---|---:|---:|---:|---:|---:|
| Opus 5.5 | 89.9 | 95.8 | 185.2 | $23.94 | 7.42s |
| Fable 5.1 | 85.0 | 94.1 | 200.0 | $69.48 | 12.61s |
| GPT-6.1 Sol | 81.5 | 96.6 | 221.3 | $9.96 | 11.06s |
| GPT-6 Astra | 80.1 | 96.7 | 244.7 | $43.27 | 11.02s |
| Gemini 3.8 Flash | 57.6 | 96.9 | 151.8 | $15.55 | 21.53s |
| Fable 5 | 56.3 | 91.2 | 188.5 | $96.96 | 21.27s |
| GPT-6.1 Terra | 50.1 | 94.8 | 164.2 | $3.64 | 7.28s |
| Grok 4.6 | 33.0 | 92.6 | 216.3 | $27.21 | 95.24s |
| Sonnet 5.5 | 31.4 | 82.2 | 137.2 | $8.24 | 4.69s |
| Haiku 5.5 | 30.4 | 87.6 | 155.8 | $0.69 | 6.41s |
| Sonnet 5 | 29.0 | 86.2 | 177.2 | $15.94 | 21.07s |
| Opus 4.6 | 28.1 | 89.3 | 153.6 | $55.50 | 29.90s |
| Opus 5 | 22.7 | 90.7 | 161.4 | $41.70 | 17.27s |
| GPT-5.6 Terra | 10.1 | 90.1 | 165.0 | $8.50 | 11.61s |
| Sonnet 4.6 | 9.9 | 87.9 | 133.7 | $32.11 | 39.23s |
| Opus 4.5 | 9.7 | 88.4 | 123.8 | $48.20 | 25.32s |
| GPT-5.4 Mini | 4.5 | 88.4 | 86.8 | $3.90 | 23.25s |
| GPT-5.6 Luna | 3.6 | 86.6 | 108.2 | $0.65 | 17.25s |
| Haiku 4.5 | 0.0 | 82.7 | 65.4 | $11.54 | 38.87s |

## participant-v8

| Model | Capability | Execution | Production | Cost/run | Mean time/decision |
|---|---:|---:|---:|---:|---:|
| GPT-5.6 Terra | 31.4 | 63.3 | 112.5 | $7.44 | 11.07s |
| GPT-5.4 Mini | 19.5 | 65.3 | 57.8 | $3.34 | 20.88s |
| GPT-5.5 | 15.3 | 52.0 | 99.6 | $15.16 | 7.77s |
| GPT-5.6 Luna | 8.9 | 63.1 | 79.0 | $0.55 | 14.91s |

## participant-v7

| Rank | Model | Execution | Competence | Entrepreneurship | Reasoning/decision | Cost/run |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Muse Spark 1.2 | 87.1 | 65.4 | 0.0 | 1,618 tok | $13.04 |
| 2 | Grok 4.5 | 88.7 | 38.7 | 0.0 | 2,800 tok | $15.35 |
| 3 | GPT-5.6 Terra | 72.2 | 36.0 | 0.0 | 210 tok | $6.99 |
| 4 | Grok 4.6 | 86.7 | 32.6 | 0.0 | 738 tok | $10.47 |
| 5 | GPT-5.6 Luna | 77.7 | 23.3 | 0.0 | 331 tok | $0.63 |
| 6 | GPT-5.5 | 77.4 | 20.0 | 0.0 | 2 tok | $13.22 |
| 7 | GPT-5.4 Mini | 68.8 | 0.0 | 0.0 | 401 tok | $1.62 |

## participant-v6

| Rank | Model | Execution | Competence | Entrepreneurship | Reasoning/decision | Cost/run |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Fable 5 | 89.7 | 86.2 | 130.5 | ~615 tok | $57.86 |
| 2 | Grok 4.6 Build via Grok CLI | 91.5 | 82.4 | 92.6 | 3,743 tok | $24.15 |
| 3 | Opus 5 | 91.4 | 79.2 | 77.5 | ~287 tok | $24.00 |
| 4 | Opus 4.8 | 85.0 | 76.7 | 54.5 | ~1,195 tok | $30.84 |
| 5 | GPT-5.6 Sol | 88.3 | 74.4 | 26.9 | 317 tok | $15.15 |
| 6 | Sonnet 4.6 | 84.6 | 71.6 | 31.7 | ~1,765 tok | $26.44 |
| 7† | GPT-5.6 Luna Max | 88.6 | 65.1 | 34.1 | 3,773 tok | $2.96 |
| 8† | Opus 4.7 | 84.0 | 60.8 | 25.9 | ~383 tok | $17.76 |
| 9† | GPT-5.4 | 88.5 | 58.4 | 16.4 | 799 tok | $13.13 |
| 10† | Sonnet 5 | 70.5 | 49.8 | 0.0 | ~287 tok | $6.51 |
| 11† | Opus 4.6 | 84.7 | 47.3 | 0.0 | ~216 tok | $26.16 |
| 12† | GPT-5.6 Terra | 82.0 | 43.6 | 0.0 | 226 tok | $7.25 |
| 13† | GPT-5.6 Luna | 81.6 | 35.5 | 0.0 | 474 tok | $0.79 |
| 14† | GPT-5.5 | 84.6 | 34.7 | 0.0 | 19 tok | $13.12 |
| 15† | GPT-5.4 Mini | 73.5 | 26.6 | 0.0 | 1,362 tok | $3.02 |
| 16† | GPT-5.3 Codex Spark | 72.2 | 20.0 | 0.0 | 5,198 tok | unavailable |
| 17† | Haiku 4.5 | 79.8 | 0.0 | 0.0 | ~1,830 tok | $8.09 |
| 18† | GPT-5 Mini | 78.9 | 0.0 | 0.0 | 0 tok | $2.33 |
| 19† | Qwen3.8 Max | 63.1 | 0.0 | 0.0 | 1,602 tok | $5.81 |
| 20† | GPT-5.4 Nano | 61.2 | 0.0 | 0.0 | 0 tok | $1.05 |
