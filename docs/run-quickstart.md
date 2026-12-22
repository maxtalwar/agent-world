# Managed run quickstart

Use the managed interface for every normal long-running model-backed run. It
validates one declarative JSON config, pins the clean source commit, creates one
isolated cohort per seed, starts each cell under a detached `tmux` supervisor,
and launches a durable job controller that owns the run through recovery and
finalization. You do not enter a worktree, keep the launch terminal open, or
babysit ticks.

See [versioned recipes](experiment-recipes.md) for selecting a benchmark version
or using its defaults in an unrestricted experiment.

## Fire off a run

Start from an example, give it a unique `run_id`, and set the exact model
boundary:

```bash
cp configs/run-configs/experiment.example.json /tmp/my-run.json
$EDITOR /tmp/my-run.json
agent-world run --config /tmp/my-run.json --dry-run
agent-world run --config /tmp/my-run.json
```

Preflight rejects existing job directories, existing output directories for any
seed (including dangling symlinks), and file-valued output ancestors before
starting any cell. Dry-run performs these destination checks without requiring
local tmux; real launch also requires tmux before creating the job.
Connector executables and authentication still require appropriate setup;
dry-run does not call providers or prove live model availability.

The real launch returns only after every immediately eligible cell and the job
controller are alive. It is then safe to close the terminal. The manager writes
`runs/jobs/RUN_ID/job.json`, one log per cell, controller heartbeat and event
files, and simulation artifacts beneath `runs/managed/RUN_ID/` unless
`output_dir` overrides that location.

Each active cell may also have one `run-pending-tick.json`. This is a bounded
write-through journal for the current frozen tick, not a run-history database:
it stores at most the accepted decisions for the living population, their
observation hashes, compact brain checkpoint state, and up to 100 current-tick
failure rows. The file has a hard 1 MB ceiling and is deleted immediately after
the advanced world checkpoint is durably flushed. Completed runs retain none of
this decision cache.

If one request fails while the other agents finish, the runner keeps those
accepted decisions, retries only unresolved agent IDs (two bounded retry rounds
with exponential backoff by default), and advances the world only after the
whole decision set is present. A later controller resume uses the same journal,
so it does not repay for or resample the successful agents. Their usage rows
remain in the active ledger rather than being quarantined as discarded work.

Exceptional provider attempts are the only additional durable telemetry. They
are appended to `run-provider-events.jsonl`; successful calls remain solely in
`run-usage.jsonl`. Every connector records each timeout, rate limit, provider
error, authentication failure, and exhausted-quota attempt with its exact agent
ID, simulation tick, request hash, attempt number, duration, failure class, and
available request/trace ID. Timeout records include byte counts and hashes—not
contents—for partial output. Terminal and pause events record aggregate counts.
The retained file is therefore proportional to failures rather than all model
calls.

Quota and authentication are the only persistent provider circuits. Quota
freezes the run until its allowance can reset; authentication pauses for user
attention. A rate limit honors its retry delay, while a timeout or transport
fault remains transient and is retried only for unresolved agents. OpenRouter's
total wall-clock deadline closes the live HTTP connection before returning, so
a retry cannot overlap a still-running abandoned request.

For a replicated benchmark, seed 11 starts first. The controller reads the
harness's recorded startup-health event and releases the
remaining seed cells only after seed 11 passes. If it fails, later seeds remain
`blocked_startup_gate`; no operator has to watch tick 5.

The controller polls local state every 30 seconds and records a durable
`progress_check` at each ten-tick milestone. Polling does not call the model.
It automatically resumes an interrupted process or transient
`provider_unavailable` checkpoint with bounded backoff, without blocking the
other seed. It never restarts a provider during an active quota sleep; if that
sleeping process dies, recovery preserves the recorded wait deadline. It does
not auto-retry an exhausted quota allowance, required login, failed
startup gate, or integrity-type failure. Those become explicit
`needs_attention` states.

If a supervisor remains alive without advancing for one hour and the latest
lifecycle event is not `run_quota_wait`, the controller terminates that stale
process and resumes its completed-tick checkpoint. Partial-tick usage is
quarantined by normal checkpoint recovery. A completed run manifest is
authoritative even if a stale wrapper session remains.

Check meaningful state without following every tick:

```bash
agent-world status RUN_ID
```

`status` includes controller liveness and its most recent heartbeat. Healthy
runs need no follow-up command. If the controller stops in `needs_attention`,
resolve the reported login, quota, or integrity condition and explicitly resume
the existing checkpoint rather than restarting the study:

```bash
agent-world resume RUN_ID
```

Resume reuses the original checkpoint, cohort, and pinned launch commit.
Already completed or currently active cells are skipped, and a missing
controller is reinstalled.

The controller automatically finalizes each newly completed benchmark seed and
reruns the study audit when another seed completes. Manual finalization remains
available for an attention-state recovery or a deliberate dry-run audit:

```bash
agent-world finalize RUN_ID --dry-run
agent-world finalize RUN_ID
```

Manual non-dry finalization runs under its own detached supervisor, so the
command returns immediately and `agent-world status RUN_ID` reports its state.
Finalization regenerates and audits each completed report, verifies completion,
integrity, usage coverage, model provenance, cost status, and protocol-specific
transfer accounting, then writes `analysis_readiness` into the managed job
manifest. A completed simulation can still finalize as `diagnostic_only`,
`needs_provenance_review`, or another blocked state.

Participant v7 transfer accounting is deterministic from each agent's declared
`gift`, `payment`, or `barter` kind. Participant v6 is different: if a completed
ledger contains gifts and no frozen classification exists, `finalize` invokes
the one-shot `gpt-5.6-sol` judge using the repository's frozen prompt and output
schema, validates every identity and evidence quote, freezes
`gift-classifications.json`, and regenerates the report. It records an attempt
before the model call and refuses to re-judge after an interrupted or invalid
attempt; `--no-classify-v6-gifts` performs only the audit and reports the
missing artifact as a blocker. Existing frozen artifacts are validated and
never overwritten. A v6 ledger with no gifts records `none_no_gifts` without a
judge call.

## Config reference

Every config has these top-level fields:

| Field | Meaning |
| --- | --- |
| `schema_version` | Must be `1`. Unknown fields are rejected rather than silently ignored. |
| `run_id` | Unique filesystem-safe identifier. It names the job, supervisors, cohorts, and default output directory. |
| `kind` | `benchmark` or `experiment`. This is an evidence boundary, not just a label. |
| `question` | Required for experiments; the concrete claim or harness behavior being tested. |
| `protocol` | Benchmark only: any registered JSON recipe ID; new current-suite configs explicitly select participant-v8-revised (the omitted-protocol legacy default remains v7). Locks the selected recipe’s certification settings. |
| `recipe` | Optional experiment defaults from any registered JSON recipe. World, effort, population, horizon, and seeds remain overridable; this does not request certification. |
| `model` | Provider boundary, callable model ID, reasoning effort, or an experimental mixed population. |
| `seeds` | Experiments default to `[11]`. Benchmarks default to the required seeds in the recipe. Fable defaults to `[41]` when available, which leaves the result provisional. |
| `world` | Preset and optional world treatments. Omit locked benchmark settings; the protocol owns them. |
| `runtime` | Horizon, population size, concurrency, quota allowance, and progress logging. |
| `harness` | Connector, conversation, validation, assignment, and startup-gate settings. |
| `output_dir` | Optional artifact root. Defaults to `runs/managed/RUN_ID`. |
| `source.commit` | Optional explicit clean Git revision. Otherwise the manager pins `HEAD` and refuses dirty tracked source. |

### `model`

For a uniform cohort, set `brain`, `id`, and optionally `reasoning_effort`:

```json
"model": {
  "brain": "zcode",
  "id": "glm-5.3",
  "reasoning_effort": "max"
}
```

`brain` selects the actual connector (`openrouter`, `codex`, `claude`,
`cursor`, `devin`, `grok`, `zcode`, `antigravity`, or `muse`); `id` is the callable model identifier
for that connector. The boundary is part of provenance: the same model name
through OpenRouter and a first-party CLI is a different run configuration.

Experiments may instead use `population`, an array of existing
`COUNT@BRAIN:MODEL` specifications. Mixed populations are rejected for a
standard benchmark.

### `world`

`preset` is one of:

- `frontier-generalists` (default): frontier world, organic economy, dispersed
  geography, neutral objective, generalists;
- `baseline`: classic world, baseline economy, shared oasis, generalists;
- `organic-generalists`: classic organic/dispersed world with generalists; or
- `experimental-organic-specialists`: classic organic/dispersed world with
  specialists.

Advanced experiment fields are `width`, `height`, `objective_mode`,
`economy_mode`, `geography_mode`, `specialization_mode`,
`action_feedback_mode`, `communication_action_cost`,
`town_ledger_action_cost`, `town_ledger_prompt_mode`,
`town_ledger_seed_mode`, `town_ledger_output_mode`, and
`codex_action_max_items`. A benchmark config should normally omit `world`
entirely because its protocol rejects incompatible overrides.

Experiments can pass additional `WorldConfig` fields in `world.overrides`.
Declare seeds in the top-level `seeds` array. A redundant override is accepted
only when it matches the sole seed. Managed preflight checks the merged world
and population before creating a job.

For ordinary experiments in the current organic economy, the following
independent settings go under `world` alongside the world preset.

```json
{"overrides": {"local_stalls": true, "trade_notice_radius": 8}}
```

- `local_stalls` defaults to false. A buyer must visit the deposit tile,
  pay and carry one lot. A present seller with room receives payment directly.
  Otherwise the entire payment stays there in seller-only piles. The seller
  sees `payments_to_collect` and uses `pick_up` with the pile ID. If the
  seller dies, proceeds become ordinary claimed piles. Unsold stock uses
  existing expiration and cancellation rules. There is no remote delivery.
- `trade_notice_radius` defaults to 0. Public open listings (`to: "any"`)
  reach the greater of this Manhattan radius and ordinary sight. This does
  not extend sight, direct targeting, price history or settlement range.

Neither setting is enabled in the published v9 recipe. See
[the trade replay](v9-communities.md#trade-replay) for the evidence.

The [interdependence example](../configs/run-configs/interdependence.example.json)
adds three independent organic-world overrides, all off by default.
`practice_returns` separates gathering skills and changes equipment returns,
`productive_sites` concentrates local production, and `recurring_inputs`
rotates the materials required for upkeep. See the
[mechanics and offline checks](interdependence.md#implemented-production-experiment).

See [local market experiments](market-experiments.md) for the B1 through B4
configs, public order books, optional construction and supply reservations.

### `runtime`

- `ticks` is the total target tick, including after resume.
- `agents` is population size.
- `max_workers` is the global same-tick decision pool. It is not the number of
  run cells. It is an operational throughput knob, not a benchmark treatment.
- `provider_max_workers` optionally sets connector ceilings by `openrouter`,
  `codex`, `claude`, `cursor`, `devin`, `grok`, `zcode`, `antigravity`, or `muse`. Every ceiling is
  still clamped by `max_workers`. Benchmark configs may set either worker
  field without becoming experimental or losing protocol compliance.
- Worker count does not change what an agent sees: the engine freezes the tick,
  collects independent decisions, and resolves them together. Tune it for
  provider capacity, rate limits, and wall-clock throughput. The run records
  the actual counts for diagnosis, but comparisons and finalization do not
  require equal counts.
- `quota_wait_hours` bounds the wait for one blocked tick after a provider limit.
  A completed tick renews the allowance; repeated resumes of the same blocked
  tick retain it. A benchmark supplies its protocol default. If the allowance
  ends before a stated reset, the harness checkpoints without an early probe.
- `sequential_decisions: true` disables concurrent decisions and therefore
  bypasses the normal worker pool; standardized benchmark configs still reject
  this separate debug mode.
- `progress` controls per-tick log lines. Managed launches enable it by default
  so the detached log remains useful. Set it to `false` to disable per-tick lines
  on both launch and resume. Controller milestones still run.

### `harness`

- `connector_profile` selects the provider invocation envelope.
- `conversation_mode` selects fresh or persistent per-agent conversations.
- `session_max_turns` bounds retained successful decisions for persistent
  sessions.
- `conversation_mode: "shared-prefix-fork-v1"` is an opt-in Codex experiment
  boundary requiring `connector-v3` and CLI 0.156+. It forks a static-only
  rulebook template for every decision, shares no agent observations, and
  accounts for template creation once. See
  [cache diagnostics and compatibility](codex-prompt-cache-20260922.md).
- `decision_mode` is `raw` or `validated`.
- `assignment_strategy` and `assignment_seed` control mixed-population
  placement.
- `startup_health_check_tick` and
  `startup_health_max_failure_rate` configure the automatic health gate.
- `no_agent_io_log: true` removes private prompt/observation evidence and is
  unsuitable for standardized benchmark provenance.

Protocol-locked benchmark settings should be omitted, not copied into every
config. The low-level CLI validates the resolved command again before any model
call.

## Benchmark versus experiment

A `benchmark` config predeclares standardized intent and invokes the named
participant protocol for every seed. Matching the same world and horizon in an
`experiment` does not make it benchmark evidence. Conversely, launching a
benchmark config creates a benchmark candidate, not automatic leaderboard
admission: completion, usage coverage, integrity, returned model identity,
accounting, and finalization still have to pass the benchmark protocol.

## What the manager hides

Each seed is an independently executing cell. Internally the manager calls
`scripts/run-isolated-cohort` so a cell cannot change source underneath another
cell, then runs that command in detached `tmux`. The isolation script alone is
not a supervisor; invoking it directly from a temporary command session can
still kill a healthy run when that session ends. Direct invocation is reserved
for managed internals and deliberate recovery.

## Resource limits and history policy

Optional `runtime.max_run_calls`, `runtime.max_run_tokens`, and
`runtime.max_run_cost_usd` apply independently to each seed/cell. They must be
positive finite values; calls and tokens must be integers. These map to
`--max-run-calls`, `--max-run-tokens`, and `--max-run-cost-usd` in the internal CLI.

Call admission includes transport retries and survives resume. Token and dollar
limits stop admitting requests when reported usage reaches the threshold;
concurrent in-flight requests can overshoot it. Missing token/cost data blocks
further admission once encountered. These are run controls, not a provider
billing cap. A receipt without a usage record is reported as unknown charge
exposure. Budget exhaustion produces a paused checkpoint with the world frozen.

Experiments can set `harness.observation_history_policy` to `bounded-v1`: all
active/offered/proposed obligations, the 12 most recent closed contracts, and
eight recent rules/agreements per group, with visible omission counts.
`full-v1` is the default and remains mandatory for benchmarks. Resume preserves
the saved policy and rejects a different one. This is an information treatment,
not a byte-equivalent prompt optimization.

Model-backed observer launches now create managed jobs. The observer persists
its selected job and reconnects after restart. Pause, resume and stop operate at
completed-tick boundaries; free survival diagnostics remain local to the
observer process.

## Evidence inventory and export

`agent-world artifacts RUN_ID` reports owned files, checksums, active sessions,
catalog references and worktrees. `agent-world artifacts RUN_ID --export DEST`
exports to a new destination only when owned processes are inactive, verifies
copied checksums, and publishes a relative-path manifest last. Stop the managed
job before exporting; merely pausing an active process is insufficient.

Neither command deletes artifacts. Retain catalog-referenced evidence, and
review unreferenced worktrees/caches only after a verified export. JSON/JSONL
artifacts are portable; pickle checkpoints require trusted compatible Python
source. Copy the event ledger beside its checkpoint when relocating it.

For Antigravity and Muse Code installation, authentication, exact model IDs,
and telemetry limits, see [native model connectors](native-model-connectors.md).

For experiments, town_ledger_output_mode may be "disabled": this removes the
board from observations, action listings, and prompts and rejects posting.
It requires town_ledger_seed_mode "none". Existing defaults are unchanged.

### Lost controller sessions

The portal's independently supervised background service checks controller
liveness every 30 seconds with ordinary local code (no model calls). If an
active job loses its entire tmux controller session, it recreates that controller
under the job lock. The controller keeps the original pinned source and handles
quota deadlines and checkpoint recovery. Completed, deferred, operator-paused,
and attention-only studies are excluded. Finalization receipts survive restart.
Failed recovery attempts use a cooldown, recorded in the job's
`controller-recovery.json`; errors also go to the portal log. The dispatcher is
recreated when needed even if there are no newly queued requests. This protects
against tmux session loss while the portal service is available; it cannot run
while the computer is shut down.

Stop an unwanted worker by its exact tmux session only. Do not terminate a
process descendant tree: a shared tmux server may own unrelated run sessions.
