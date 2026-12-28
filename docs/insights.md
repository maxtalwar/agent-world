# Insights journal

A running log of the interesting things this project has taught us about
specific models, about LLMs in general, and about running agent societies.
This is the project's institutional memory: benchmarks and experiments answer
the question they were built for, but the surprising things they reveal along
the way die in chat transcripts unless they land here.

**If you are an agent working in this repo: when a run, experiment, debug
session, or benchmark surfaces something genuinely interesting — a model
quirk, a capability inversion, an emergent behavior, a harness effect that
masqueraded as model behavior — append an entry.** Rules:

- One entry per insight, newest first, dated.
- State the insight in one bold sentence a stranger could evaluate, then the
  evidence with concrete numbers and pointers to runs/docs. No evidence, no
  entry.
- Distinguish model behavior from harness artifacts explicitly — several
  entries below exist precisely because the two were conflated at first.
- Update or strike entries that later evidence overturns; note why. Do not
  silently delete.
- Routine results (model X scored Y) belong in benchmark reports, not here.
  The bar is: would a researcher who read every leaderboard still be surprised?

## 2026-12-27 — A jointly built shelter hosted every Astra High trade

**All three formal exchanges in the unmodified v9 high-effort world involved
the three builders of structure-15, at that shelter.** Agents 5, 10 and 3
built it at (13,7) over ticks 19–28. Agent 10 bought one food from 3 at
tick 31 and two from 5 at 35, each for one coin per food. At 52 agent 5
asked for wood for one coin. Agent 3 agreed at 53, chopped one wood at
55 and delivered it at 56. Agent 5 had no wood before settlement, then
used its only wood to craft a spare tool at 57. That purchase followed
food sales but could also have been funded from starting coins.

The low-effort seed-11 control posted no trades. It did negotiate access
at ticks 22–23, with a verified well grant but no reciprocal farm grant
from agent 3 to 5. Higher effort coincided with a small trading circle.
A single matched pair cannot identify a reliable effort effect.

See `runs/managed/astra-high-v9-commerce-20261227/seed-11/` and
`runs/managed/gpt-6-3-astra-v9-20261219/seed-11/` at commit `c6bc306`,
especially `run.jsonl` (contributions, speech, inventories, trades and
crafting), `run-usage.jsonl` and `run-report.md`. Both used ten agents
and 80 ticks. Astra 6.3 identity and effort are requested settings.

## 2026-12-24 — A traveling buyer returned to a second delivery at home

**One agent participated in every B3b trade and resold a stone that arrived
at its home stall while it was buying another stone across the map.**
At tick 90 agent 6 took two preserved food from agent 5's offer at (11,11),
leaving stone as item-9. At 91 agent 5 bought a different stone for two
preserved food at (2,9), carried it east and supplied farm upkeep at 94.
At 95 it collected item-9 and sold that stone to agent 3 for four coins.
Agent 3 collected item-10 and supplied its farm at 96. Agent 5's stated
purpose for the western trip was upkeep. The surplus sale shows opportunistic
resale, with no evidence it planned the trip for arbitrage.

Neither B3 nor B3b attempted reserve_order. B3 agent 9 saw trade-29 without
wood at 103, chopped one at 104 and sold it at 105. The second lot expired.
B3 completed 18 transactions across six recurring pairs, B3b five across
four pairs. The regional layout saw one of 26 mining actions at boosted
sites versus 15 of 22 in B3. One world per condition cannot establish a
geography effect.

Seed 11, ten generalists, 120 ticks, requested Astra 6.3 low, commit
`12ef5ab`. See `runs/managed/astra-markets-{b3,b3b}-20261223/seed-11/`,
`run.jsonl` (agent_observation, agent_response, accept_trade, pick_up,
maintain_structure), `run-snapshot.json` (trades and market_history) and
[experimental settings](market-experiments.md).

## 2026-12-23 — An expired wood order became a store with individual accounts

**Opus 5.6 completed a four-wood purchase despite two failed acceptances and an expired order, then kept verifiable individual balances in the resulting store.** Seed 11 trade-13 failed on carrying capacity. Agent 5 built directly, agent 3 paid four food and granted access, and the order expired at tick 60. At 77 the owner flagged six missing food. Agent 5's explanation matched its actual tick-75 withdrawal and its remaining balance of 20 out of 57. Accounting was fallible elsewhere. In seed 73 a one-fiber shelter grant drew three successful payments. See [the v9 comparison and ledger lines](opus56-v9-exchange.md).

## 2026-12-22 — Buyers brought the wood for a miner's shelter

**In B2d one generalist obtained all eight wood for a shelter through
stone sales, then gave customers access to the mountain.** Agent 7 started
the shelter at (7,9) on tick 22, called buyers to the mine at 43, accepted
offers from agents 4, 9, 1 and 3 for 2, 3, 2 and 1 wood at 46, 48, 49
and 53, and contributed 2, 5 and 1 wood at 46, 50 and 53. The build
record credits a single builder. Four other agents supplied the wood.

Agent 7 mined 13 of 39 stone, accepted nine of ten trades, received all
ten coins exchanged and finished with 14. It granted mining access to
agents 4, 9, 1 and 5 at ticks 83–87. Agent 4 mined two stone at 85, used
one for farm upkeep at 87 and filled agent 1's standalone wood-for-stone
bid at 89 with the other. The mountain ended with zero stone. Agents 7
and 3 supplied five upkeep deposits to the central market. No orders
were posted through it.

Both physical-delivery worlds recorded zero contract proposals, so this
seed cannot establish an effect of restricting contract discovery. B2c's
seven standalone four-coin stone bids all expired. Across 240 appearances
in other agents' start-of-turn observations, 12 showed the observer had
stone, all away from the deposit. Movement within a tick remained possible.

Evidence from `runs/managed/astra-markets-{b2c,b2d}-20261222/seed-11/`,
commit `7355ef0`, requested Astra 6.3 low, 120 ticks. See `run.jsonl`
(observations, speech, mine, accept_trade, contribute, grant_access),
`run-snapshot.json` (market_history, trades, tiles, contracts) and
[experiment conditions](market-experiments.md).

## 2026-12-22 — A stone supplier traded across the map without a market

**One generalist mined 15 of 41 stone and participated
in 20 of 29 settlements in a world where nobody started a market building.**
In B2b, agent 5 exchanged ten stone (six for coins, four for preserved food).
It earned 20 coins from stone and four from fiber, spent 24 on preserved
food, wood and fiber, and finished with its initial four. At ticks 74–77
it sought replacement tool materials and bought wood and fiber. It crafted
a tool at 81. This is repeated monetary use of an endowed item. The engine
gave everyone four coins at spawn.

All 29 B2b settlements used pre-existing delivery contracts. Replaying spawn
and move events in ledger order places the parties on different tiles for
27 of 29 B2b deliveries, 14 of 14 in B1 and four of four in B2a. Open
contracts are visible worldwide and delivery checks inventory and capacity
without requiring travel. All five new public orders across these worlds
were bids for stone. None filled. The central B2a site even received three
maintenance contributions. This comparison cannot separate preference for
contracts from their advantage in visibility and transport.

Evidence from seed 11, 120 ticks, ten generalists each, commit `8152ee9`,
requested Astra 6.3 low. See `runs/managed/astra-markets-{b1,b2a,b2b}-20261222/seed-11/`
in each case, especially `run.jsonl` (mine, agent_response, move and
contract_settled), `run-snapshot.json` (trades and market_history) and
`run-report.md`. See [market conditions](market-experiments.md) and
[the previous interdependence run](astra-interdependence.md).

## 2026-12-21 — A canceled order hid an attempt to earn coins

**In Astra's seed-11 interdependence run, a supplier mined stone to earn
coins but a neighbor supplied the farm before the contract cleared.**
Agent 5 observed contract-9 open at tick 91, mined two stone and attempted
acceptance. Agent 4 canceled earlier in the same resolution after agent 9
announced its return. Agent 9 restored the farm that tick. All 15 spot
or delivery proposals offering coins went unfilled, while three barter
trades supplied upkeep. All ten agents still collected at least four
staples each year. [Ledger audit and limits](astra-interdependence.md).

## 2026-12-19 — A shared store covered crop loss without a direct gift

**In Astra's seed-41 crop-loss continuation, a farmer with no warehouse
construction share ate two stored food and then filled the store with six
fiber, despite zero direct gifts in the entire branch.** At tick 84 agent
6 normally ate from its plot. After the loss it withdrew the same meal
under existing permissions. Agent 4 used three of the six fiber for upkeep
at 86 and 91. In ordinary spring the engine denied agent 6 permission to
maintain the store, so it enlisted contributor 9 to do it. The store never
fell below 93 food in either branch, and 6 was still a large lifetime net
depositor. This shows shared provisioning and delegation, leaving rationing
and redistribution unresolved. [Both branches and evidence](astra-spring.md).

## 2026-12-19 — Coins bought goods but rarely circulated

**In 30 certified v9 worlds, agents posted 105 offers giving coins and
only five asking for them, and just one world showed a recipient paying
a different person later.** Of 29 coin recipients observed again, none
saw a third party listing goods for coins. In GPT-6.2 Sol seed 11, agent 1
received coins for food and farm access, then posted its own bids for
upkeep fiber, filled by 10 and 9 at ticks 68 and 72. The initial four
coins alone could cover those bids. This suggests a way to investigate
circulation without assuming that a token already functions as money.
[Ledger reconstruction, production patterns and proposed controls](interdependence.md).

## 2026-12-19 — Sellers blocked purchases even after depositing goods

**In 30 v9 worlds, 23 of 42 failed purchases could clear individually
if sellers could collect payment later.** Twelve sellers lacked room and
eleven were absent with an otherwise feasible sale. The larger participation
problem starts earlier. Of 220 offers, 209 appeared to another agent but
only 107 appeared to someone carrying the requested payment. Astra tried
no purchases. [Replay and limitations](v9-communities.md#trade-replay)
include four imperfect world reconstructions and the distinction between
individual attempts and additional realized sales.

## 2026-12-19 — Shared shelters outlasted the deals that built them

**In 30 certified v9 worlds, agents formed 100 guest–shelter relationships
and 76 spanned at least ten ticks, yet nobody created a formal group.**
In `gpt-6-3-astra-v9-20261219`, seed 41, agents 4, 6 and 9 shared shelter
structure-7, then stocked structure-16 together. The largest food depositor
had zero construction share. At ticks 74 and 78 they asked each other to
leave room for upkeep. Spring never arrived, so the ledger cannot tell us
whether the group would ration its surplus. In the certified set, 55 of
67 ownership-based upkeep denials followed explicit permission to use the
asset. The engine distinguishes users from maintainers. See the
[case history, audit and proposed tests](v9-communities.md).

## 2026-12-19 — GPT-6.3 Astra nearly eliminated last-winter damage while barely reasoning

**GPT-6.3 Astra scored 88.8 on certified participant-v9, 17.5 points above
Fable 5.2 (71.3), while recording 2.2 reasoning tokens per decision.** Only
294 of its 2,400 decisions recorded any reasoning; GPT-6.1 Sol averaged 107
tokens and GPT-6.2 Sol 47.5 at the same low effort. Astra led on every seed:
its worst (82.6, seed 41) beat the best seed of Fable 5.2 (76.1), GPT-6.1 Sol
(74.4), GPT-6.2 Sol (71.6) and Opus 5.5 (61.8). The gap is survival in winter.
Across three seeds Astra's agents lost 9 health points in the last winter,
against 198 for Fable 5.2 and 204 for GPT-6.1 Sol, and 335 over the whole run
against 842 and 1,026. None of its damage events involved hunger. It supplied
structure upkeep more often (225 times, against 114 and 142), stored goods
more often (198, against 15 and 68), and made fewer invalid actions (203,
against 461 and 405). Those differences accompany the result; no controlled
run shows which one caused it. Farming does not explain it alone: seed 41 had
only 10 farm actions. Same recipe, seeds, scoring and worker limits, with no
failed timing calls. The Codex CLI was newer (0.177.3), so a small harness
contribution is not excluded. Runs: `gpt-6-3-astra-v9-20261219`,
`claude-fable-5-2-v9-20261129`, `gpt-6-1-sol-v9-20261128`,
`gpt-6-2-sol-v9-20261128`, `claude-opus-5-5-v9-20261127`.

## 2026-12-19 — Retrying a frozen tick changed the measured cost of a decision

**The database missed 79 provider attempts in six published results even though
the run reports retained them.** The builder read only the main usage ledger.
Nine partial-tick files listed in [the catalog](../data/run-sources.json) for
included trials accounted for the gap. In `web-claude-haiku-4-5-20251001-cdc35c0408ed`,
26 attempts across seeds 11 and 41 raised the v8.1 mean from 37.68 to 38.87
seconds per decision and the list-price estimate from $11.28 to $11.54 per
world. These attempts consumed time without advancing the world. Count them
once for cost and retry time, exclude idle waits, and keep them out of accepted
decisions. Rebuilding against the same reports changed no scores or ranks.
V9 still measures speed with a separate sequential replay.

## 2026-12-15 — The scripted demo mistook exhaustion for a reason to keep working

**In the five-agent README example, 151 of 154 invalid actions came from
trying to move or work without enough energy.** At `fef19fa`, seed 11,
25 turns, the script never rested. Across seeds 1–100 with the same settings
it produced 14,655 invalid actions and 296 deaths among 500 agents. The
simpler script gathers food and water, checks carrying room and movement
costs, and rests. In the same worlds it produced zero invalid actions,
14 contention failures and zero deaths by turn 25. It also dropped mining,
chopping and crafting, so this comparison cannot isolate the effect of rest.
This is a change to the scripted example only. See
[`SurvivalBrain`](../agent_world/agents.py) and the seed-11 regression in
[`test_world.py`](../tests/test_world.py).

## 2026-12-02 - Claude costs were understated because the CLI writes 1-hour cache entries

**Every Claude run on the v8.1 and v9 boards priced its prompt-cache writes at Anthropic's 5-minute rate (1.25x input), but the Claude CLI writes them with the 1-hour lifetime (2x input), so Claude costs were 25-37% low.** A benchmark-identical call (same flags and auth environment) on each CLI version the boards used (2.1.263, 2.1.303, 2.1.332) reported only `ephemeral_1h_input_tokens`, and every local CLI transcript since 2.1.266 shows no 5-minute writes at all. Corrected v9 costs per run: Fable 5.2 $43.61 to $60.06, Opus 5.5 $20.24 to $27.66, Fable 5 $63.79 to $82.81, Sonnet 5.5 $6.32 to $8.81, Haiku 5.5 $0.58 to $0.72; on v8.1, Opus 5.5 $17.89 to $23.94 and Fable 5.1 $53.99 to $69.48. OpenAI runs record no cache writes and are unchanged, and the July Claude runs on older boards never recorded writes separately, so they are unchanged too. Harness pricing, not model behavior: scores, tokens, and timing are unaffected. All rates were also checked against the Anthropic and OpenAI pricing pages.

## 2026-11-30 - GPT-6.2 Sol trailed 6.1 on one bad final winter; it invested far less

**GPT-6.2 Sol (60.3) scored below GPT-6.1 Sol (65.1) on certified participant-v9 because of one seed: it beat 6.1 on seed 11 (71.6 to 57.5) and nearly matched it on 73 (71.3 to 74.4), but lost seed 41 (37.9 to 63.4) in the last winter.** On seed 41 the two societies were close at tick 70 (644 and 697 health points), then 6.2 took 241 points of last-winter damage against 57, almost all cold and storm exposure (208 points across nine agents). It had completed 3 of 7 shelters it started (6.1: 5 of 6); the damage clustered on tiles beside a private shelter at (7,8) owned by one agent, with others asking for access while exposed. Across all seeds 6.2 invested much less than 6.1: 6-16 farm actions against 12-55 and 4-10 preserved-food batches against 15-30. With about 16 points of single-seed noise on v9, the 5-point average gap does not separate the two models. Timing: the sequential check gives 8.93 s per decision against 6.1's 8.45 s; the run's 31 hours were Codex plan waits, since each 5-hour window lasted about five minutes of benchmarking. Model behavior, not harness: same recipe, seeds, scoring, connector, and worker counts (`gpt-6-2-sol-v9-20261128`, `gpt-6-1-sol-v9-20261128`).

## 2026-11-29 - GPT-6.1 Sol's 20-second decisions were Codex slowing down under parallel load, not the model

**GPT-6.1 Sol's v9 time per decision (20.6 s) was about 2.5x its own v9 pilot (8.3 s) with the same CLI (0.163.0), prompts, and reasoning tokens (about 105-110 per decision), because the certified run sent about 30 Codex calls at once instead of 4.** Certified `gpt-6-1-sol-v9-20261128` ran three seeds at 10 workers each; pilot `gpt-6-1-sol-v9-pilot-20261106` ran one seed at 4 workers; v8.1 `gpt-6-1-sol-v81-20261019` ran two seeds at 4 workers (10.8 s median). Every call succeeded on its first attempt, startup and first byte were fast (well under a second), and only generation time grew; medians were about 13 s with 10 calls in flight and about 20 s with 30, steady across every usage window, so the account's throughput was shared across parallel calls. Claude did not show this: Opus 5.5 at 18 parallel calls averaged 4.96 s. Harness and provider effect, not model behavior: time per decision on the board depends on how many calls ran at once, so compare it only at matched parallelism. Scores are unaffected, since every agent decides on a frozen tick.

## 2026-11-29 - On v9, GPT-6.1 Sol beat Opus 5.5 by investing; Opus talked and foraged

**GPT-6.1 Sol (65.1) overtook Opus 5.5 (56.1) on certified participant-v9 by using the investment mechanics Opus ignored, reversing their v8.1 order (Opus 89.9, Sol 81.5).** Seeds 11/41/73, low effort (`gpt-6-1-sol-v9-20261128`, `claude-opus-5-5-v9-20261127`). Sol built 6-9 farm plots per seed, tended them 12-55 times, made 15-30 batches of preserved food and 1-5 tools, and stored food; it took 297-506 food per run and almost no hunger damage (0-2 hunger ticks). Opus built 1-2 farm plots, tended 0-11 times, made 0-3 batches of preserved food, stored almost nothing, and took 150-200 food per run with 35-41 hunger ticks per seed, concentrated in the second year. Opus built shelters earlier (tick 14-16 against Sol's 21-29), so Sol lost more in the first winter, but Sol's second winter cost 49-80 health points against Opus's 69-249. Opus also sent roughly four to six times as many messages (571-615 per run against 106-175) without trading more. Per seed, Opus won seed 11 (60.0 to 57.7) and Sol won 41 and 73; the 9-point gap is near v9's run-to-run noise. Model behavior, not harness: same recipe, seeds, and scoring; Sol ran on Codex and Opus on Claude Code.

## 2026-11-28 - v9 opened the top of the board but pushed mid-tier Claude models to the floor

**On certified participant-v9, Opus 5.5 scored 56.1 while Sonnet 5.5 (5.9) and Haiku 5.5 (0.4) nearly collapsed, though all three were within 60 points of each other on v8.1 (89.9, 31.4, 30.4).** Runs `claude-{opus,sonnet,haiku}-5-5-v9-20261127`, seeds 11, 41, 73 at low effort, all clean. Sonnet ended with 6, 2, and 4 of 10 agents alive and Haiku with 3, 0, and 2; Sonnet's Execution fell to 80.2. v9 now separates the top well but compresses everything below a strong model toward zero, so it may not rank weaker models against each other. Model behavior, not harness: same connector, seeds, and source commit for all three.

## 2026-11-20 - Two identical Opus 5.5 runs of the v9 world differed by 16 points

**Rerunning Opus 5.5 on the same v9 world, seed, and source commit moved its leaderboard-formula score from about 41.5 to about 25.4, so single runs on one seed cannot resolve differences smaller than roughly 15 points.** Runs `claude-opus-5-5-v9-seeded-v3-20261107` (41.5, eight alive, three farm plots) and `claude-opus-5-5-v9-seeded-v3-repeat2-20261112` (25.4, all ten alive, no farming, shelters only). The world, rulebook, shock schedule, and soil are seed-determined and identical; only the model's sampled choices differ, since each decision is a fresh conversation. The repeat was paused at tick 49 for quota and an expired sign-in and resumed from its checkpoint, which does not change what agents see. The same Opus 5.5 scored 87.3 and 92.5 on the two v8.1 seeds, where survival is near saturated; the harder world spreads outcomes. This applies to every single-run comparison in the v9 work: the -36 shock effect stands, but soil (-5), plain-word seasons (+3), and the gap between the two investment versions are within noise.

## 2026-11-08 - Opus 5.5 shrugged off the two v9 changes that broke Terra

**Low effort and a second winter cost GPT-6.1 Terra about 17 and 22 points each, but together they cost Opus 5.5 only about 8; nearly all of Opus's v9 drop came from the rest of the v9 world.** Update the same day: stacking the remaining changes one at a time showed the shocks alone account for about 36 of Opus's 46 points (79.6 to 43.4 in `claude-opus-5-5-v81-low-winters-shocks-20261108`); soil and plain-word seasons moved it -5 and +3, within noise. Opus farmed only 6-11 times per run, so it lived on wild food and the regrowth-cutting droughts and cold snaps hit it directly. Seed 11, one run per cell, v8.1 leaderboard formula (final health minus 10% of last-winter damage). Opus 5.5: v8.1 medium 87.3 (`claude-opus-5-5-v81-20261018`), v8.1 low about 80.9 (`claude-opus-5-5-v81-low-20261108`), low plus a second winter about 79.6 with all ten alive (`claude-opus-5-5-v81-low-winters-w10-20261108`), full v9 `seeded-v3` about 41.5 with two deaths (`claude-opus-5-5-v9-seeded-v3-20261107`). Terra's one-change runs (`terra-ablate-*-20261106`) lost 14-20 points to low effort and 20-25 to two winters, while its weaker v1 shocks and hidden facts did nothing. The likely reading is that v8.1 is close to solved for Opus, so removing thinking time or adding a winter barely matters, whereas v9's stronger shocks, soil, or plain-word seasons still bite. Those three were bundled in the Opus run and are not yet separated. Execution stayed at 95-96 in every Opus run, so the losses are strategic, not invalid actions. Model behavior, not harness: all runs used the same Claude Code connector and seed, and worker counts (4 vs 10) do not change what agents see.

## 2026-10-19 - The Opus 5.5 jump did not carry to Sonnet 5.5; GPT-6.1 Sol matched Astra at a quarter of the cost

**On participant-v8-revised, Sonnet 5.5 (31.4 Capability) landed level with Sonnet 5 (29.0) and Haiku 5.5 (30.4), while Opus 5.5 scored 89.9, so the 5.5 generation's survival gain was Opus-specific.** All three of those smaller models lost about 39-40 health per original agent in the final winter (Sonnet 5.5 40.05, Haiku 5.5 39.55, Sonnet 5 38.9), versus 6.25 for Opus 5.5, and lost 2-4 agents each. Sonnet 5.5's seeds (32.5/30.3) are tighter than Sonnet 5's (42.3/15.6), but the means overlap. Effort and thinking do not line up with the result: Haiku 5.5 averaged an estimated 612 reasoning tokens per decision and Sonnet 5.5 75, yet they scored about the same. Haiku 5.5 did it for $0.56/run, against $6.01 for Sonnet 5.5. Separately, GPT-6.1 Sol (81.5, seeds 76.4/86.5, zero deaths) matched GPT-6 Astra (80.1, seeds 81.4/78.8) within seed variance at $9.96 versus $43.27 per run. That is a tie, not a demonstrated win. Evidence: `runs/managed/{claude-sonnet-5-5,claude-haiku-5-5,gpt-6-1-sol}-v81-20261019/`, and `model_score_reanalyses` and `model_results` in `data/model-benchmarks.sqlite`. Every Claude call returned its exact requested model; Sol identity is requested-only, as for Astra (Codex CLI 0.163.0).

## 2026-10-18 - Opus 5.5 beat Fable 5.1 on v8.1 while thinking less than Opus 5

**Opus 5.5 took first place on participant-v8-revised (89.9 Capability vs Fable 5.1's 85.0 and Opus 5 (1M)'s 22.7) with zero deaths, at about a third of Fable 5.1's API-list cost and fewer estimated reasoning tokens per decision than Opus 5.** Replicated seeds 11 and 41 scored 87.34 and about 92.5 after endpoint-winter-damage-v1 rescoring. Mean final-winter health loss per original agent was 6.25, against 44.05 for Opus 5 (1M) and 11.5 for Fable 5.1 (seed 41 only). Original full-horizon capability was 96.2 vs 77.5 for Opus 5, execution 95.8 vs 90.7, and deaths 0 vs 2. Mean decision latency was 7.4s vs 17.3s, and estimated reasoning was 77 vs 287 tokens per decision, so the gain did not come from more visible deliberation. Cost/run is $17.89 at Opus 5.5's own $4/$0.20/$5/$20 rates. The original reports were priced by the `claude-opus-5` prefix fallback ($23.0 and $23.3) and stay unchanged. Confounds that are not isolated: the run used Claude Code 2.1.303 (2.1.263 rejects this model), so the CLI differs from earlier Claude v8.1 runs; Opus 5.5 cannot disable thinking, so the recipe's Claude thinking budget may not bind the same way; and reasoning-token counts are estimates. Evidence: `runs/managed/claude-opus-5-5-v81-20261018/seed-{11,41}/run-report.json`; `model_score_reanalyses` and `model_results` in `data/model-benchmarks.sqlite`; all 1,200 usage records report response model `claude-opus-5-5`.

## 2026-09-22 - Interleaving removed the apparent Astra cache advantage

**Astra and Sol had identical cache-hit class counts when their static content and call order were controlled, and both degraded late in the same pass.** Two counterbalanced seed-11 first-tick experiments made 40 decisions plus four template initializations on CLI 0.156.0 at medium effort. Twenty observation hashes matched across swapped model assignments and all static rulebook hashes matched. Each model had 17 near-template reads, two partial reads, and one miss; the two misses occurred consecutively about 14 seconds apart, despite same-model idle gaps below 31 seconds. This contradicts a persistent Astra-over-Sol cache advantage, not the earlier measurements. Time-varying cache availability/routing is plausible, but not proven, and Sol's earlier rulebook differed. Transferring the new hit frequencies to the original prompt/output budgets projects about 30% Astra and 22% Sol savings versus recorded benchmark costs, with substantial pass-to-pass variation. The same review estimates conditional 1h-to-5m Claude savings of 22% for Fable 5.1 and 19-20% for Opus 5, while identifying that historical ledgers omitted TTL splits and leaderboard costs already used 5m pricing. [Measurements, limitations, and reproduction](cache-followup-20260922.md).

## 2026-09-22 - A large matched cache saving need not beat a historically warm run

**Native shared-prefix forks cut today's Astra and Sol input costs sharply, but Sol's historical baseline already cached better than the new sample.** In 42 managed calls at medium effort (seed 11, ten matched observations per condition), Astra forks read 14,336 cached tokens on 10/10 decisions versus zero fresh hits; Sol forks had five full-prefix hits, four partial hits, and one miss versus two partial fresh hits. Input cost fell 85.8%/63.9%. Including template cost, historical prompt growth, and fixed historical output budgets projects current-CLI full-run savings of 75.5%/51.2%. Against the actual historical ledgers, however, the projected costs are only 43.2%/2.8% lower: historical Sol cached 14,080 tokens on 371/500 calls. A sensitivity retaining old total prompt budgets makes Sol 13.9% more expensive. This is a harness/cache-routing finding, not a model capability improvement, and ten sequential calls cannot establish sustained or subscription-quota savings. [Full evidence and reproducible analysis](cache-cost-study-20260922.md).

## 2026-09-22 - Native forks can cache the rulebook, but cumulative counters can hide the saving

**Codex's cache boundary was partly a session-routing issue, and naive fork accounting counted the shared prompt twice.** In a bounded low-effort Luna diagnostic, CLI 0.154 fresh calls used 11,033 input tokens with zero cache reads. Official CLI 0.156 adds shared cache affinity to ephemeral forks: two of three forks read 11,008 cached tokens out of 11,760 new input tokens; one missed. The CLI reported 23,079 input tokens because it included the template's already-billed 11,319. The new opt-in `shared-prefix-fork-v1` mode shares a static-only rulebook template, never a sibling observation or decision, and records template cost once plus per-fork deltas. This supersedes the earlier claim below that no native connector path could cache our content. It does not establish a full-run saving or quota conversion, and the fixed initialization exchange is a new conversation treatment. [Evidence, accounting, and compatibility review](codex-prompt-cache-20260922.md).

## 2026-09-19 — Opus startup exposed a contract the connector never sent

**Opus 4.8's 41/50 startup validation failures cannot establish failure to follow instructions that the OpenRouter request omitted.** The pinned JSON-object request named the four top-level keys but did not transmit the nested decision schema: 27 responses used object-valued memory entries and 14 lacked message mode. Reconstructing the system prompt from the checkpoint matched all 50 recorded prompt hashes. The failures are real, but their attribution is confounded by a connector contract-communication gap; a schema-supplied diagnostic has not yet been run. The startup gate preserved seed 11 at tick 5 and prevented seed 41 from starting. See [the evidence and monitoring review](reviews/opus48-startup-20260919.md).

## 2026-09-22 - The expensive prompt tokens were the harness's cache policy, not the rulebook

**Half of a Fable 5.1 decision's cost was a cache write of content that is never read.** Per decision, Claude Code sends ~5,800 cached harness tokens, our ~2,100-token rulebook (already cached, byte-identical across all 600 calls), and a ~1,400-token observation. On a subscription Claude Code defaults to a one-hour prompt cache, whose writes bill at 2x input; it writes the observation on every call and, because each decision is a fresh conversation, never reads it back. Cache writes were 48% of per-call cost against 2% for all cached reads. Setting `CLAUDE_CODE_PROMPT_CACHE_TTL=5m` keeps the rulebook cached and drops the write rate to 1.25x, about 17% of run cost, with no change to what the model sees. Codex shows the mirror image: its cache hit boundary sat at exactly 7,936 tokens across every layout tried, so our content is billed at full price there and no connector-side change fixed it. Shrinking the rulebook, the intuitive fix, would have saved about 1% on Claude. Evidence: `runs/managed/web-claude-fable-5-1-22113c5f3d1f/seed-41/run-usage.jsonl`, `runs/managed/gpt-6-astra-v8-revised-20260907/seed-11/run-usage.jsonl`, captured requests and sequential-call cache measurements on Sonnet 5 and Luna, 2026-09-22.

## 2026-09-12 - A clean final ledger concealed regenerated decisions

**One Grok harness cancellation discarded nine other responses while the final report still reported clean integrity.** Grok 4.5 seed 11 paused at completed tick 15 with one affected agent, although the event text said every agent failed. The retained partial ledger contains nine nonzero-output responses and one zero-output attempt; the pinned session discarded the entire pending tick. Final accounting includes 543 attempts versus 533 committed decisions, so cost coverage is complete but decision continuity is not. This is a harness effect, not model unreliability. See [the completion review](reviews/grok45-completion-20260912.md).

## 2026-09-12 - A stable wrapper fingerprint concealed a CLI self-update

**An unchanged executable wrapper hash did not guarantee an unchanged connector payload.** Gemini 3.8 seed 11 resumed beyond tick 25 with the exact saved wrapper, but its underlying agy binary changed from `93eb2118` to `38f130cd` despite the wrapper setting `AGY_CLI_DISABLE_AUTO_UPDATE=1`. Recovery was stopped, retaining the checkpoint and decisions for an explicit evidence decision. This is a harness provenance failure, not model behavior. See [the recovery review](reviews/gemini38-environment-recovery-20260912.md).

## 2026-09-10 - Devin's built-in summarizer did not honor Kimi selection

**A tool-less Devin summarizer accepted `--model kimi-k2-7` but stored the diagnostic session as `swe-2-high`.** The bounded validation returned the requested JSON and zero tool calls, which alone would have looked successful; ACP labeled the model only “Summarizer”. Native session metadata exposed the mismatch. This is a connector model-selection effect, not evidence about Kimi's capabilities. The benchmark remains at tick 0 and the unsupported catalog option was removed. [Validation evidence](kimi-devin-interface-blocker-20260910.md).
## 2026-09-10 - A generic credit error concealed a model-specific weekly cap

**Claude refused Fable calls at 100% model-weekly usage while the same account still had 54% session and 45% general-weekly capacity.** Native OAuth usage exposed the exhausted window only in the structured `limits` array, while the CLI said “out of usage credits” without a reset. This connector observability gap caused repeated backoff checks and misleading continuation labels, not simulated agent behavior: the Fable 5.1 seed-41 world stayed frozen at tick 12. The native reset was 21:00 UTC September 10, and the recovery scheduled 21:01 UTC without changing simulation source. [Evidence and recovery](claude-fable-weekly-reset-20260910.md).

## 2026-09-09 - A single seed reverses the Sol–Gemini comparison

**Gemini 3.7 beats Sol 70.37 to 32.80 on seed 11, but loses 30.20 to 43.01 on seed 41 under the current v8.1 capability score.** Across 13 accepted paired models, seed 41 reverses four pairwise rankings relative to the pooled leaderboard and seed 11 reverses eight. This is observed run/seed sensitivity, not evidence that a connector caused the difference; single runs per seed cannot distinguish world difficulty from response randomness. The result motivates a consistent, disclosed seed-41 budget exception for Fable, not a claim that seed 41 is unbiased. [Analysis and hashed evidence](fable-seed-selection.md).

## 2026-09-08 - Informal commerce changes the Astra comparison differently in each recipe

**Restored v6 Astra settled two formal offers to historical Sol's one, while v6.1 Astra had zero formal settlements but 15 already-classified service-payment transfers to matched Sol's nine.** A 24-world channel audit links all 20 Astra v6/v6.1 classified payment legs to observed access, construction, storage or upkeep benefits, without treating installments or shared benefits as separate trades. The v6.1 shelter funded by two tick-10 handoffs only became active and publicly accessible at tick 28; fulfilled eventually does not mean prompt settlement. Opus 5 also has 16 commercially classified transfer legs behind just three historical v6 formal settlements. Thus the misleading headline is not solely an Astra classifier failure: formal-event accounting, transferred payment legs and completed bargains measure different things. V8.1's separate omitted-kind default and Astra's one-of-seven procurement result remain as previously documented. See [the comparison, definitions and limitations](trade-channel-audit-20260909.md) and [hashed evidence and event annotations](trade-channel-audit-20260909.json). This is retrospective analysis, with original scores and admission unchanged.

## 2026-09-08 - Grok's ledger activity did not translate into survival

**Grok low posted 407 ledger notes yet retained only 5/20 agents; disabling the feature retained 11/20 and doubled own-capital output from 172 to 348.** Both matched seeds improved in sustained competence (+15.12 and +22.07), while ledger-on made more trade offers (39 versus 25) but completed the same three trades. This is a diagnostic combined-feature effect, not proof that posting itself caused harm. Quota recovery preserved archived histories, usage prefixes and all nine cached decisions; all four cells have clean decision integrity and full accepted-decision usage coverage. See [the comparison and hashed evidence](grok-low-ledger-results-2026-09-08.md). Medium-effort Grok remains deferred.


## 2026-09-08 - More ledger posting did not imply more formal trade

**In matched v6.1 worlds Astra posted 498 notes to Sol's 87 and built 30 structures to Sol's 13, yet Sol completed 15 formal trade events to Astra's zero.** All ten agents posted in each seed. Both have concrete note-followed-by-construction episodes: Astra's three-agent shelter at seed 41 tick 13 and Sol's two-agent shelter at tick 47 after a tick-45 stone-delivery direction. Astra retained 20/20 agents and 80.8 health per original agent versus Sol's 19/20 and 48.65. These are observed model differences under v6.1 affordances, not proof that note volume caused survival or that historical v6 had a board. Original source differences remain documented. See [the comparison and hashed evidence](v61-ledger-comparison-20260908.md). No leaderboard admission is made.

## 2026-09-07 — Astra's informal economy exposes a missing-label default, not solved market conversion

**Seven of Astra's 13 successful v8.1 transfers omitted a commerce kind and were silently recorded as gifts; only one of seven deduplicated goods-procurement solicitations reached settlement.** Raw agent_response actions distinguish two explicit payments, four explicit gifts, and seven omissions; pinned world.py defaults absent kind to gift. Five omissions supplied shared-infrastructure upkeep. A narrower denominator of three fully quantified procurement bargains gives 1/3; neither rate counts unpriced shared-access projects or ongoing upkeep. All evidence-backed priced commitments settled, but that is only one case. Six cooperative construction projects completed, while other promises were superseded or handoffs failed on capacity/adjacency. This supports practical local coordination, not a claim that Astra solved the historical trade funnel. A gift-only classifier cannot recover contribution/access settlement channels or failed offers. See [the audit and caveats](astra-v81-exchange-audit.md) and [hashed sources and episode annotations](astra-v81-exchange-audit.json).

## 2026-09-07 — Astra built resilient local cooperation without a formal market

**Astra lost no health after winter in either v8.1 seed, while every other model in the nine-model comparison continued deteriorating; its zero accepted-trade count nevertheless hides a completed paid delivery.** The no-healing seeds 11/41 ended with 20/20 survivors, mean health 81.25, 15 shelters, eight stores, and 106 maintenance actions. In seed 11, agents 1/5/6 jointly completed shelter at tick 15 and storage at tick 24; all three finished at 100 health. In seed 41, agent 5 offered four coins for two stone at tick 35, agent 3 delivered and completed the shelter at tick 36, and payment occurred at tick 37. Local water access and other conditions confound any causal claim that cooperation alone produced the health advantage. This is strong subsistence and practical coordination, not evidence of an elaborate market: no groups or formal accepted trades emerged. See [narrative, comparable scores, caveats, and exact ledger pointers](astra-v81-narrative.md).

## 2026-09-08 — The v6 recipe name did not freeze historical world capabilities

**A new Astra run labeled Participant v6 used a global message board absent from the historical Sol v6 world, so its clean completion alone does not establish historical comparability.** Study `web-gpt-6-astra-1dafc66aaaea`, launch `13f7616e76b21edef0bae6b551c7589d6fe59531`, completed seeds 11/41 with clean integrity, full usage coverage, and frozen gift classification. Its `run.jsonl` files record 243 and 255 `ledger_note` events. Historical Sol seed 11 (`runs/benchmarks/gpt-5-6-sol-participant-v6-provisional-seed11-20260728-195329/seed-11/run-manifest.json`) pins `7bbff8db635a0ea32a40c9bc812ca93c7ab34d65`. Comparing `interface.py`, `rules.py`, and world source between those commits shows added global ledger observations/instructions and organic delivery contracts. The current v6 recipe inherits these capabilities even though its horizon, population, medium effort, survival parameters, and scoring revision still match. `stateless-v3`/`stateless` versus `connector-v3`/`fresh-conversation` are documented aliases, not evidence of a behavior change. The world-capability drift is substantive; its effect on Astra's score is not measured. Preserve this run as completed evidence, but do not describe it as identical to the historical Sol condition. The release-projection safeguard exposed this issue; it did not cause it. **Follow-up:** the owner requested historical v6 restoration and named the message-board treatment v6.1. Replaying both historical Sol seeds on the restored engine and both Astra seeds on the v6.1 engine exactly reproduced endpoint health, survival, inventories and positions. See [restoration and launch safeguards](benchmark-recipe-restoration-20260908.md).

## 2026-09-07 — Fable's fast quota exhaustion was not a token-use explosion

**Fable 5 exhausted a session allowance after 134 decisions in about eight minutes, while comparable v8.1 decisions used only 7.1% more input and 0.9% more output than v6.** The historical study recorded Max; the current CLI initially reported Pro. **Follow-up correction:** the user had paid for a Max month and scheduled a next-cycle Pro downgrade. The CLI was already current at 2.1.263; completing a fresh subscription sign-in changed its reported tier to Max. This confirms stale CLI metadata, not a verified loss of paid entitlement. The authenticated web Usage and Billing pages subsequently confirmed active Max (5x), while the session remained 100% used and both weekly meters remained 8%; the login refresh did not restore usable allowance. V8.1 also overlaps two four-worker cells, whereas the historical seeds ran separately. Cache reads cover 67.7% of current input, and 140 started requests resolve to 134 distinct successful decisions plus six quota refusals, with no retry storm. Both worlds then froze until the stated reset. Whether stale metadata affected server quota enforcement, and the exact attribution of the user's reported 8% weekly usage, remain unverified. This is an operational/entitlement finding, not a change in model capability. See [counts, source artifacts, plan evidence, and caveats](fable-v81-usage-investigation.md).

## 2026-09-07 — Winter resilience and terminal food buffers disagree

**Gemini 3.7 retains more endpoint health than Sol, but Sol carries more food in both matched worlds and loses far less health during the final spring.** In the no-healing v8.1 seeds 11/41, winter health loss per original agent is 24.15 for Gemini versus 38.45 for Sol; final-spring loss reverses to 8.30 versus 2.75. All three Gemini deaths occur during that final spring. Sol carries 57 food across the two worlds versus Gemini's 10 and operates eight farms versus two. Another 104 food is concentrated in two private Sol stores in seed 41, so a pooled stockpile comparison exaggerates the breadth of that buffer. Gemini survivors have better water reserves. These are observed world outcomes, not a connector-effect claim or evidence of what an unrun extension would do. See [evidence and caveats](sol-gemini-terminal-supplies.md) and [endpoint/winter rescoring](v81-endpoint-winter-rescoring.md).


## 2026-09-07 — Healing can raise scores without materially reducing damage

**Gemini's completed healing pilot gains 5.89 health-score points while total damage barely changes; a wider Sol–Mini score gap likewise does not imply a wider damage-prevention gap.**
Across seeds 11/41, Gemini 3.7 Flash loses 946 HP without healing and 938 HP
with it, restores 357 HP, and improves survival from 17 to 20 of 20 original
agents. Exact temporal accounting attributes 5.16 of its 5.89 score-point gain
to restored health, with 0.73 from changed damage amount/timing. This is not a
causal counterfactual: healing changes later trajectories. Sol's health-score
lead over Mini widens 1.74 points, but relative restored-health credit adds 2.31
points while the damage component narrows the gap 0.57. Thus gap widening can
reflect recovery rather than prevention. All twenty compared cells completed
with clean report integrity and full usage coverage. Actual HP loss is clipped
to remaining health, deaths and exposure are reported explicitly, and all 200
agent health balances reconcile. No general capability ordering is inferred.
Evidence: [damage investigation](regeneration-damage-investigation.md), its
reproducible script and source-hashed per-agent JSON.

## 2026-09-07 - Completed Gemini recovery narrows the Sol gap

**More restored health did not imply a higher final population-health score.** Sol restored 382 HP versus Gemini 357 across seeds 11/41, yet Gemini finished at 70.95% original-population health with 20 survivors versus Sol 68.60% with 19. Regeneration narrowed the full-horizon Gemini-minus-Sol gap from 5.0533 to 2.6067 points. All eight comparison reports are clean with complete usage coverage; nonconcurrent controls, stochastic decisions and Gemini requested-only identity limit attribution. See [final comparison](health-regeneration-final-comparison.md) and its exact per-tick evidence.

## 2026-09-07 - Regeneration separates survival from health discrimination

**Healing narrowed the Sol-Terra health gap while widening the Sol-Luna and Sol-Mini gaps; better survival did not always raise full-horizon health.**
In the completed two-seed Codex pilot, mean Sol-minus-Terra full-horizon
health fell from 11.56 to 9.61 points, while Sol-minus-Luna rose from 13.49
to 16.46 and Sol-minus-Mini from 21.71 to 23.45. Luna seed 41 gained four
survivors (3 to 7), but full-horizon health fell from 67.015 to 66.4783;
tail health rose from 9.1417 to 20.7333. Clean decision quality and complete
usage coverage support a behavioral interpretation, with stochastic variation
and nonconcurrent controls still limiting causality. This does not establish
cross-provider discrimination or justify recipe admission.
Recovery qualification also differed: Sol met the conditions on 62.3% of checks,
Terra on 46.6%, Luna on 28.3%, and Mini on 29.2% (including full-health checks).
Thus the mechanic rewards sustained reserves unevenly; it is not a uniform
health bonus. The expanded report now also includes Gemini through tick 44,
explicitly too early to test its baseline late-death pattern.
Evidence: [expanded comparison](regeneration-expanded-results.md) and its
linked per-cell JSON preserve source paths, health, death and recovery evidence.

## 2026-09-07 — Sol's regeneration pilot raised health while production fell

**Conditional health recovery improved Sol's health score in both matched
seeds, but did not improve final survival or production in this pilot.**
Both regeneration runs completed 60 ticks with zero model-output or external
failures. Seed 11/41 capability changed from 73.95/81.26 to 86.22/85.66;
production from 180.67/223.83 to 160.83/167.83; final survivors from 10/10 to
9/10. Final total health rose from 365/470 to 655/717 out of 1,000 per world.
The engine recorded 84/107 health-recovery events. Each world had 10 Sol
agents at medium effort; the treatment was two health points of recovery after
two stable, damage-free ticks with at least half food/water/energy reserves. This is a two-seed
stochastic pilot, not proof that regeneration reduces production. It shows
that raising the health-based capability metric alone does not establish
better survival strategy or economic outcomes.
Evidence: `runs/jobs/regen2-sol-20260907/job.json` and the `seed-{11,41}`
`run-report.json` / `run.jsonl` files under `runs/managed/regen2-sol-20260907/`;
controls under `runs/managed/gpt-5-6-sol-v8-revised-20260906/`.

## 2026-09-07 — Cumulative quota waiting can make healthy progress look blocked

**A lifetime quota-wait allowance prematurely stopped Claude runs that had
successfully recovered between provider windows.** Sonnet seed 11 in
`web-claude-sonnet-5-f8f540cb1847` waited at ticks 36, 41 and 45. Its ledger
correctly parsed the 03:50, 08:50 and 13:50 Pacific resets, but summed
16,677.7 + 17,343.6 + 9,178.8 seconds against one 43,200-second allowance.
The third wait therefore ended around 11:32 Pacific, before the real 13:50
reset, producing an unnecessary refusing call and an attention state.
Haiku's sibling run reached the same cumulative cap. This is infrastructure
accounting, not model behavior. The repair renews the episode allowance only
after a completed tick, preserves aggregate wait telemetry, and refuses to
probe before a known reset when a single episode exhausts its allowance.
See [Claude quota recovery](claude-quota-recovery-2026-09-07.md).


## 2026-09-06 — Antigravity schema completion can look like forbidden tool use

**Generic Antigravity stream tool events can be internal schema-finish retries,
not external tool execution.** The four latest paused cells of
`web-gemini-3-6-flash-medium-8c4e0fb57817` (ticks 11/10) and
`web-gemini-3-7-flash-medium-1ae63d77303d` (27/28) retained native sessions whose
non-planner steps were exclusively type 132 `finish`, with no subtrajectories.
For example session `d463793f-3d2b-461b-b3cd-499646f0d4ce` rejected an oversized
schema field before completing. The adapter had counted its two generic tool
updates as external activity. A read-only native-record check now distinguishes
exact finish calls and rejects missing, malformed, foreign or external evidence.
Old failed stdout was not retained; native SQLite step payloads are the evidence,
corroborated by a bounded CLI 1.1.27 structured-output probe. Earlier failed
sessions without retained records remain unverified. Recovery preserves original
checkpoints and source, and requires provenance review before certification.

## 2026-09-06 — Revised runs improve full-horizon health for all three models

**The revised cohort improves health even when old and new runs use the same
equal-weight measure, so the displayed increase is not solely a scoring change.**
Pooled original-population mean health on seeds 11/41 changes as follows:
gpt-5-6-terra: 61.13 -> 66.05; gpt-5-6-luna: 56.88 -> 64.12; gpt-5-4-mini: 50.28 -> 55.90. All six new worlds completed 60 ticks with clean
integrity and complete usage. Revised Capability ranks Terra, Luna, Mini;
per-action Execution still puts Mini above Luna. The comparison is before/after
with variable provider responses, not a randomized causal estimate of corrected
capacity feedback. Original ledgers cannot be exactly rescored under new
per-action telemetry. Sources: the two recipe groups in
[data/run-sources.json](../data/run-sources.json), their report cohort raw
health_point_ticks/health_point_tick_capacity counts, and the
[revised leaderboard](model-leaderboard.md). Historical
[original-v8 scores](model-leaderboard-v8-original.md) remain frozen.

## 2026-09-05 — Whole-plan execution reverses the ranking on unchanged v6 decisions

**Mini's execution lead can be created by changing the score alone, while
v8's capability inversion depends strongly on the late survival window.**
Applying the new whole-plan rule to old v6 evidence yields Mini 66.49,
Terra 61.90, Luna 60.07, and 5.5 57.49. In actual v8 runs, Mini submits
1.68 actions per decision versus 5.5's 3.54, while legacy action feasibility
favors 5.5 (81.28 versus 75.59). On the first 50 ticks of the new runs,
health-based capability ranks Luna 34.77, 5.5 32.15, Mini 31.86; at tick 60
it ranks Mini 19.49, 5.5 15.30, Luna 8.86. These are score and horizon
effects, not proof that general model ability reversed. The audit also found
shared capacity failures mislabeled as resource absence; their causal effect
on performance remains untested. [Audit and hashed evidence](v8-first-cohort-audit.md).
The subsequent [action review](v8-action-review.md) fixes capacity feedback
and implements per-action scoring with exact outcome telemetry; published
scores and existing pinned runs remain unchanged.

## 2026-09-05 — Separating sustained health from wealth changes the Luna board interpretation

**A health-only capability review nearly ties Luna high with and without the
board, despite the board-off advantage in the old composite competence score.**
On the same two seeds, board on has better full-horizon health (72.571 versus
67.550) but lower final-season health (24.071 versus 25.613). Their geometric
means are 41.80 and 41.59. The earlier competence gap (33.29 versus 43.01)
also reflected terminal living wealth and execution. The farming and endpoint
health advantage without the board remains real; the broader claim that the
board worsened every aspect of the society is not supported. This is a change
in the measured construct, not new model behavior or a retroactive leaderboard
revision. [Scoring review and source hashes](v8-capability-execution.md).

## 2026-09-05 — More reasoning amplified board use but reduced farming with the board present

**Luna high reasoning improved competence in all four paired comparisons,
while the town board coincided with much less agriculture at high effort.**
Across seeds 11/41, high/off completed five farms and 25 harvests versus one
farm and two harvests for high/on. Both retained eight of twenty agents,
but endpoint health was 230 versus 96; high/on posted 323 notes, consuming
8.58% of nominal AP. Low/on posted 100 notes (2.92% AP) and slightly improved
competence versus low/off (27.17 versus 25.29). The board's high-effort pooled
competence penalty (43.01 to 33.29) is mostly seed 41: seed 11 improves
0.61 points, seed 41 loses 21.02. Board on also delayed first deaths in both
high-effort worlds. This is a behavioral interaction worth investigating,
not proof that communication is harmful or that AP cost is the cause.
All eight diagnostic cells share one source commit, clean integrity, and
complete usage coverage; output-contract failures are retained.
[Results and evidence](luna-ledger-factorial-results-2026-09-05.md).

## 2026-09-05 — Missing native charges appeared as free calls in shared reports

**Twenty successful native smoke-test decisions with unreported monetary cost
were rendered as zero-dollar calls by Agent World's shared summaries.** Both
new adapters retained `cost: null`, but the CLI summary and run-report header
summed `cost or 0`. The first ten Antigravity and ten Muse decisions therefore
appeared free despite no reported charge and no equivalent API rate card.
Shared aggregation now distinguishes a complete known cost from a reported
subtotal with missing calls; markdown says provider cost unavailable. This is
an accounting artifact, not evidence of either model's efficiency. The original
reports remain beside corrected ones as `run-report-before-cost-fix.*`.
Evidence and immutable ledger hashes:
[readiness report](native-connector-validation-2026-09-05.md) and local
`runs/diagnostics/native-connectors-20260905/validation.json`.
Regression coverage: `tests/test_usage.py` and `tests/test_run_report.py`.

## 2026-09-04 — Muse's completion metadata does not establish returned model identity

**Muse Code 1.0.3 reports its requested model as the completed model even when
the provider response names a different model, and its stdout omits usage
available in the retained session log.** A loopback fake Responses server
returned `provider-reported-different` to a request for `muse-spark-1.3`.
The native `model_completed.model` event still named `muse-spark-1.3`.
Agent World therefore records it as native configuration with requested-only
provenance, not observed provider identity. In the same offline protocol test,
synthetic usage of 100 input, 20 output, 50 cached, and 8 reasoning tokens was
absent from stdout but present in the retained root-run completion. Mirrored
goal-attribution records must not be counted a second time. Earlier offline
echo inspection also showed default reminder tasks; disabling their runtime
capabilities reduced the fixture to one model request per decision. These are
harness artifacts, not evidence about Muse Spark's capabilities or live costs.
Evidence: `tests/test_muse_native_offline.py` (installed native binary, loopback
server, including an alternate returned model), `tests/test_native_headless_brains.py`
(trace deduplication and reminder auditing), and
[connector notes](native-model-connectors.md). No live model quota was used.
## 2026-09-07 — Ledger adoption did not reliably improve Luna's longer-run outcomes

**Luna wrote substantially more public notes with the ledger enabled, but the
completed 50-tick comparison did not show a consistent survival benefit.**
At low effort, ledger-on produced 54/46 notes and 1/2 accepted trades across
seeds 11/41 versus zero notes/trades with it disabled; survivors remained 3/1.
At high effort, ledger-on produced 160/163 notes but survivors changed from
3/5 to 6/2 and accepted trades from 6/5 to 7/3. Thus additional communication
was not itself a reliable measure of useful coordination. These matched
10-agent frontier experiments retain the one-AP posting cost, use only two
world seeds, and include model-output mistakes (0–5 per cell, zero reported
external-decision failures). They do not establish a general harmful or
beneficial ledger effect. [Conditions, diagnostic scores, and evidence](ledger-followup-status.md).

## 2026-09-07 — Flash leads average health without leading production or final survival

**Gemini 3.7 Flash's v8.1 lead over Sol reflects health over time, while Sol
produces more and retains more survivors; equal nominal effort also hides a
fivefold difference in reported reasoning.** Both use the same recipe digest,
ten agents, 60 ticks, and seeds 11/41. Gemini scores 82.66 Capability versus
77.61, but Production is 171.50 versus 202.25 and final survivor counts are
9/8 versus Sol's 10/10. Seed-level Capability reverses: 90.06 versus 73.95
on seed 11, and 75.25 versus 81.26 on seed 41. Two seeds cannot establish a
stable model ordering.

Gemini records about 1,736 reasoning tokens per call versus Sol's 338 despite
both requesting medium effort. These are provider-reported token counts, not
matched compute budgets. Its API-equivalent cost is $5.84 versus $25.42 per
seed under the recorded pricing projection: cheaper token rates and cached
input allow substantially more reported deliberation at lower estimated cost.
The estimate covers accepted-decision usage, not every discarded/retried call
or subscription expenditure.

The recorded behavior differs: Gemini 3.7 has 784 communication events versus
539, but only three accepted trades versus fourteen; harvest output is 104
versus 894 accounting units across the two seeds. This is consistent with
different strategies, not evidence that communication caused the health lead.
An earlier-health advantage is directly scored by this recipe; general
intelligence, richer economic coordination, and long-run sustainability are
not established by the first-place rank.

Both manifests record fresh-conversation connector-v3 operation and identical
world configuration for each seed. The retained Antigravity connector disables
tools, MCP, skills, plugins and command execution. This inspection finds no
configured extra-tool or persistent-session advantage, but does not isolate
native harness prompts or prove equal effective reasoning budgets. A matched
cross-harness experiment and more seeds would distinguish these explanations.
The previously accepted source-recovery exception remains documented; this
analysis neither changes admission nor treats missing traces as proof of tool use.

Evidence: [Gemini seed 11](../runs/managed/web-gemini-3-7-flash-medium-1ae63d77303d/seed-11/run-report.json),
[Gemini seed 41](../runs/managed/web-gemini-3-7-flash-medium-1ae63d77303d/seed-41/run-report.json),
[Sol seed 11](../runs/managed/gpt-5-6-sol-v8-revised-20260906/seed-11/run-report.json),
[Sol seed 41](../runs/managed/gpt-5-6-sol-v8-revised-20260906/seed-41/run-report.json),
the adjacent manifests and usage ledgers, [pricing projection](model-leaderboard.md),
and [source-recovery review and owner acceptance](reviews/gemini-v81-provenance-20260907.md).
Connector invocation inspected at c94b8afd; its agent_world tree is unchanged
from Sol's launch commit 39232e47. Recovery changes are covered by that review.

## 2026-09-06 — High effort widens the 5.5/Mini health gap, but helps both models

**On matched seed 11, raising effort improves both societies and widens GPT-5.5's
Capability lead over Mini from 2.36 to 8.20 points without changing the score.**
5.5 moves from 57.64 to 74.49 Capability and four to nine survivors; Mini moves
from 55.28 to 66.28 and three to seven. Reported reasoning per call rises
81 to 385 for 5.5 and 1,377 to 3,464 for Mini. Thus 5.5 remains far more
token-frugal even at high, but its zero-reasoning fraction falls from 79.55%
to 25.26%. This strengthens, without proving, the under-deliberation hypothesis.

The outcome change is not simply fewer invalid actions: Mini's Execution
falls 89.19 to 88.50 while Production rises 82.00 to 116.00, with two farms
and a storage structure replacing no completed structures. 5.5's hunger-damage
events fall 71 to 10, and it completes seven farms versus two. More surviving
agents also experience more winter-exposure events, so raw exposure-event
counts should not be mistaken for worsening winter management.

All four worlds reached 60 ticks with clean integrity and full usage coverage.
They share world configuration, static prompt and CLI version; Mini's older
baseline source differs only in launcher plumbing, not simulation or connector
behavior. Model/effort identity is requested-only, not independently returned.
These are one-seed historical comparisons, not independent repeated trials;
do not generalize the gap or tune the score to reproduce it. The high worlds
remain diagnostic experiments, excluded from the medium leaderboard.
[Reproducible comparison and evidence hashes](capability-effort-comparison.md).

## 2026-09-06 — Grok 4.6's missing v6 rank was an unaudited fingerprint false positive

**The corrected Grok 4.6 study was excluded despite running the same v6 world;
its unknown fingerprint came from adding the Grok provider boundary and later
reporting maintenance, not from a different behavioral benchmark.** Both seeds
ran from pinned commit `8bbd62e`, finished at tick 50 with clean integrity and
100% usage coverage, and resolved to `grok-4.6-build`. Against admitted v6
commit `e8057f0`, all common world, rules, interface, parser, engine, and scoring
sources were unchanged; the two changed common fingerprint files only registered
the new provider and its worker limit. A fresh pooled-count rescore reproduced
91.45 execution, 82.41 competence, 92.60 entrepreneurship, and 303.50 productivity
exactly. This shows why an unknown fingerprint should trigger review rather than
automatic permanent exclusion. [Full audit](grok-4-6-v6-fingerprint-audit.md).

## 2026-09-06 — The 5.5/Mini health tie conceals different survival paths

**GPT-5.5 keeps agents alive longer, but Mini's living agents have higher mean
health; those effects cancel in the mean-health score.** On the completed v8.1
seeds 11/41, 5.5 has 80.67% living original-population agent-ticks at mean
conditional health 69.96, versus Mini's 75.42% at 74.12, yielding Capability
56.43 versus 55.90. Sol scores 77.61 with 20/20 final survivors, so the field
is not presently at a shared health ceiling. 5.5 still records zero reasoning
tokens on 81.04% of calls, but a causal performance penalty remains a hypothesis.
The audit also verifies that irreversible health makes equal-time mean health
a time-weighted sum of damage; early mistakes persist even after stable behavior.
A toy recovery test shows conditional healing can reward recovery while free
healing can hide ongoing damage. [Methods, source hashes and probe](capability-health-audit.md).

## 2026-09-06 — Corrected capacity feedback improves output without uniformly deepening the economy

**Across four models on matched seeds, consistently rescored health and production
improve in every pair, while the largest production gains do not require more
farming.** Sixteen deterministic replays reproduce the full terminal states and
health trajectories, enabling exact per-action scoring of pre-telemetry runs.
Execution improves in seven of eight pairs; Mini gains 11.97 pooled points.
Capacity failures fall from 778 to 367. Terra Production rises 112.50 to 165.00,
but its farm harvest output falls from 150 to zero and completed farms from five
to two. This is consistent with better feedback supporting extraction and survival,
not proof of stronger economic complexity or an isolated causal effect: provider
responses vary between historical runs. [Full matched audit and source hashes](v8-feedback-comparison.md).

## 2026-09-03 — ZCode usage gaps erased cache savings but retained text made reasoning recoverable

**The GLM 5.3 ZCode benchmark recorded every cache read as zero because the
connector omitted ZCode's exact `cacheReadTokens` spelling, while its missing
provider reasoning subtotal can be reconstructed closely from text ZCode
retained locally.**
The connector already recognizes and tests `reasoningTokens`, but ZCode 0.16.5
persisted `reasoning_tokens = 0` and omitted that field from each raw provider
usage object even when its stream diagnostics recorded `reasoning-delta`
events. ZCode nevertheless retained complete reasoning text for 929 of 930
calls: 15,250,150 characters. Retokenizing each preserved reasoning block with
Z.ai's published GLM 5.3 tokenizer yields 4,466,301 reasoning tokens, or
4,802.5 per call. As a cross-check, retokenized reasoning plus visible output
fell only 1–4 tokens short of provider output on every call—1,877 tokens total,
or 0.0398%—consistent with hidden block separators. The result should therefore
be reported as an estimate (`~4,802 tok/decision`), not as provider-supplied
telemetry. Separately, all 930 session IDs matched ZCode's local `model_usage`
rows, which contained 8,747,072 `cache_read_input_tokens`; the Agent World
ledgers recorded zero because `zcode_brain.py` accepts `cacheReadInputTokens`
but not the emitted `cacheReadTokens`. Repricing the recovered usage at Z.ai's
published GLM 5.3 rates per million tokens—$1.40 uncached input, $0.26 cached
input, and $4.40 output—gives $14.575577 for seed 11 and $12.141778 for seed
41, or $13.358678 per run. The reports and catalog should be corrected only
after the parser, rate card, and deterministic recovery path are implemented
and tested together. Future ZCode calls now recognize its cache-read and
cache-write field names and record an explicitly labelled
`estimated_output_minus_visible` reasoning count; a nonzero provider-reported
reasoning count automatically takes precedence.
Evidence:
`agent_world/zcode_brain.py`,
`runs/benchmarks/glm-5-3-zcode-participant-v6-native-max-seeds11-41-20260901-175704`,
ZCode's local read-only `model_usage` rows for the 930 recorded session IDs,
ZCode's local retained message parts, `https://docs.z.ai/guides/overview/pricing`,
and `https://huggingface.co/zai-org/GLM-5.3`.

## 2026-09-03 — GLM 5.3 built a strong service economy despite failing one decision contract in five

**Across its two clean-integrity Participant-v6 diagnostic cells, GLM 5.3
created unusually strong enterprise and service activity even though 208 of
930 decisions failed the model-output contract, exposing a sharp split between
economic planning ability and concise schema compliance.** The pooled result
scored 62.55 competence, 80.60 entrepreneurship, and 135.88 economic
productivity: 12 of 20 agents survived, 14 structures were completed, 14 trades
settled, and 95.625 units of enterprise supply were recorded, including 34.625
of classified service income. Seed 11 produced an active commodity market and
two access-sharing shelter ventures; seed 41 produced a public-fee well with
three payments and a contributor dividend, plus paid shelter access and
survival aid distinguished by the frozen gift classifier. Reliability was much
weaker: 187 of the 208 failed decisions were overlong `intent` fields. No
provider, quota, harness, or ambiguous-envelope failures contaminated these
cells, so this is attributable model behavior rather than fabricated world
activity. The run remains diagnostic rather than leaderboard-certified because
it used the new ZCode connector and native Max effort instead of the closed v6
provider set and standardized medium effort. For context, the GLM 5.2 v6 pair
had pooled competence 13.27, one survivor, two structures, and zero enterprise,
but those OpenRouter/medium cells had invalid integrity; the provider, effort,
and integrity differences prevent treating the gap as a controlled
model-version effect.
Evidence:
`runs/benchmarks/glm-5-3-zcode-participant-v6-native-max-seeds11-41-20260901-175704`,
compared diagnostically with
`runs/benchmarks/glm-5-2-openrouter-participant-v6-replicated-seeds11-41-20260818-120919`.

## 2026-09-01 — A live terminal session is not a detached run supervisor

**Two healthy checkpointed ZCode cells vanished within seconds of the
15-minute boundary because they were launched as long-lived command sessions,
not under the repository's detached process pattern.** Both processes started
at 10:59 local time; their last partial-tick usage writes landed at 11:14:42
and 11:14:57. Neither ledger contains `run_completed`, `run_paused`,
`run_stopped`, or `run_failed`, both run manifests remained `running`, and the
kernel journal contains no OOM or killed-process evidence. Seed 41 had passed
its tick-5 health gate and seed 11 had correctly frozen at tick 2 for a ZCode
rate-limit wait before the external interruption. This was an operational
supervision failure, not model or provider behavior. Recovery reused the exact
checkpoints, cohort worktrees, and launch commit under a detached `tmux`
supervisor; the cells were sequenced to keep account-wide ZCode concurrency at
four rather than eight.
Evidence:
`runs/benchmarks/glm-5-3-zcode-participant-v6-native-max-seeds11-41-20260901-175704`.

## 2026-09-01 — An omitted provider prefix turned a ZCode rate limit into a fake model collapse

**A ZCode `[1302][Rate limit reached for requests]` response was cached as a
quota failure inside the connector but omitted from v6's shared failure
taxonomy, so 184 provider refusals were laundered into agent `wait` actions and
the world advanced to tick 50 as if GLM 5.3 had chosen them.** Seed 11 made only
19 real provider calls for 203 recorded decisions: 18 valid decisions, one
confirmed model-contract failure, and 184 cached quota messages. Because the
quota prefix was unrecognized, the five-tick health gate reported success,
all agents died by tick 23, and the run emitted a normal completion report.
This was a harness artifact, not model behavior and not a valid score. The
parallel seed 41 was manually stopped at completed tick 9; its preserved
ledger contains 85 valid decisions and five model-contract failures, plus ten
usage rows from the interrupted incomplete tick. The repair adds every ZCode
failure class to the common taxonomy and a regression proving the exact 1302
message discards the incomplete tick and pauses at the completed-tick
checkpoint. Both original cells are retained but explicitly invalidated; a
clean study must launch from the repaired commit rather than resume evidence
whose source fingerprint lacked the guard.
Evidence:
`runs/benchmarks/glm-5-3-zcode-participant-v6-native-max-seeds11-41-20260901-171953`,
`agent_world/metrics.py`, `tests/test_session.py`.

## 2026-09-04 — Failure classification can manufacture or suppress agent behavior

**The infrastructure can change whether a world tick advances without any model changing its decision quality.** In offline probes against commit `2d073da`, two distinct connector-boundary failure messages advanced a two-agent world to tick 1 as wait actions, while an ordinary valid intent—“Avoid unauthorized access to stores.”—paused the world at tick 0 as an authentication failure. The same synthetic brain exception failed sequential execution at tick 0 but advanced concurrent execution to tick 1. The runner routes failures using intent-message classifiers, and its ambiguous-boundary guard requires identical messages across the population.

A separate probe submitted `record_agreement` with `parties: null`. The declared decision schema accepted it, but world resolution raised `TypeError` after earlier mutations. The resulting checkpoint still said tick 0 while containing agent 1's new memory and both agent-response events. This is a partial world transaction saved as recoverable state.

These are synthetic harness findings, not evidence about any model's behavior or a claim that specific historical trials were affected. They show why typed infrastructure outcomes and atomic tick commits matter to interpreting apparent inactivity, survival, and reliability. Reproductions and captured outputs: [infrastructure audit](infrastructure-audit-2026-09-04.md), findings 1–2, and [evidence.json](../reports/infrastructure-audit-2026-09-04/evidence.json). No model calls were made.

## 2026-09-02 — Historical OpenRouter reports omitted paid partial-tick work

**Before durable per-agent tick caching, OpenRouter's final run reports
understated provider-reported spend because successfully billed completions
discarded during an interrupted tick were moved out of the main usage ledger.**
The verified catalog contains $15.385143 of provider-reported cost in the main
usage ledgers for its OpenRouter cells plus $0.366992 in preserved partial-tick
ledgers, making captured attempted spend 2.39% higher than the final-ledger
total. Of that omitted amount, $0.349820 came from 24 structurally valid
completions; the remainder was returned-but-invalid output that could still be
billed.

The effect varied by model. Qwen3-8-Max's two admitted cells report $11.619590
in their final ledgers but have another $0.331152 across 20 valid discarded
decisions, so captured attempted cost was 2.85% above the reported two-run
total. GLM-5.2 seed 41 has $2.032603 in its final ledger and $0.035840 in its
partial ledger, including $0.018668 from four valid completions. These are lower
bounds on actual billing because a server-side request that completed after the
client's hard deadline can be charged without returning usage telemetry.

This is a harness accounting effect, not a model-efficiency result. The
canonical database recomputes API-list-price-equivalent cost from each admitted
main usage ledger, and the JSON report's provider-reported total uses that same
ledger, so neither figure was inflated by the wasted calls; both omitted them.
The pending-tick journal now preserves valid decisions and their usage through
retry/resume, preventing this specific undercount in future runs. Evidence:
`data/model-benchmarks.sqlite`,
`runs/benchmarks/qwen3-8-max-openrouter-participant-v6-replicated-seeds11-41-20260818-120919/`,
and
`runs/benchmarks/glm-5-2-openrouter-participant-v6-replicated-seeds11-41-20260818-120919/glm-5-2-v6-seed41-fence/run-usage-partial-tick-33.jsonl`.

## 2026-09-02 — Harness lifecycle events were visible model input across resumes

**Public run-control bookkeeping was entering agents' recent-event context, so
resuming an otherwise frozen tick silently changed the prompt and prevented a
valid pre-pause decision from being reused.** A focused pause/resume regression
created the same tick-zero world twice and found the cached observation hash
changed after `run_paused` and `run_resumed` were appended. Inspection showed
that `_recent_visible_events` excluded private agent I/O but not public
`run_started`, `run_paused`, `run_resumed`, quota-wait, health, or benchmark
checkpoint events. Those are operator facts, not events inside the simulated
world.

The observation boundary now excludes only enumerated harness-control event
types while retaining real public simulation events such as broadcasts. The
resume regression proves that one accepted decision is reused and only the
unresolved agent is called; a separate observation regression proves a real
broadcast remains visible while five representative control events do not.
Evidence: `tests/test_session.py::SimulationSessionTests::test_resume_reuses_accepted_decisions_and_calls_only_unresolved_agent`
and `tests/test_world.py::WorldEngineTests::test_observation_does_not_expose_harness_control_events`.

## 2026-09-02 — Adding a provider connector without its integrity prefixes can fabricate behavior

**Main contained a callable ZCode brain but omitted every ZCode prefix from the
shared failure classifier, which could turn a timeout sentinel into an ordinary
agent `wait` and advance the world against a failed provider.** The missing
integration covered quota, provider, ambiguous-boundary, model-output, confirmed
contract, and harness classifications. The historical GLM-5.3 launch commit did
contain these prefixes, so this was not the cause of its tick-44 pause; it was a
forward regression on main uncovered while testing the new retry journal.

ZCode now participates in the same integrity categories as the other seven
connectors, and the regression asserts all seven classifications directly.
Evidence: `agent_world/metrics.py` and
`tests/test_metrics.py::DecisionFailureClassificationTests::test_zcode_failures_participate_in_integrity_classification`.

## 2026-09-02 — A durable model process is not the same as a durable benchmark job

**Per-seed detachment prevented terminal loss but did not prevent nearly seven
hours of zero-work delay when recovery depended on a wrapper session rather
than terminal evidence; durability has to cover the entire job state machine.**
In the GLM-5.3/ZCode Participant v6 study, seed 11 wrote its completed tick-50
manifest at 01:44:54 PDT, while seed 41 did not resume from its tick-38
checkpoint until 08:32:15 PDT: a 6h47m handoff gap with no model work. The
ad-hoc follow-up script polled `tmux has-session` for the previous wrapper,
even though the completed manifest was already authoritative. Earlier stop/fix
handling also left seed 41 inactive for 3h32m.

This delay was distinct from 5h05m of recorded ZCode quota sleep and from the
model's genuine latency: 903 successful calls had 67–79 second seed medians,
142–169 second p95s, and roughly 4.6 million completion tokens. The managed
workflow now launches `agent_world/run_controller.py` for the entire lifecycle,
prioritizes terminal manifests over stale sessions, independently recovers
safe checkpoints, records ten-tick milestones and 30-second heartbeats, and
automatically finalizes completed benchmark evidence. Evidence:
`runs/benchmarks/glm-5-3-zcode-participant-v6-native-max-seeds11-41-20260901-175704/`.

## 2026-09-01 — ZCode quota reset timestamps use provider-local wall time

**ZCode's Z.ai Coding Plan errors report five-hour usage-cap reset timestamps
without a timezone, but the clock is Asia/Shanghai; treating it as UTC made a
healthy frozen run look stuck and forced blind quota probes.** GLM-5.3 seed 11
received the cap at 00:24:33Z with a request ID beginning `20260902082433` and
`reset at 2026-09-02 10:44:55`; those two clocks identify the true reset as
02:44:55Z. The parser also did not accept singular `reset at`, so it used
5/10/20/30-minute exponential polling, accumulated 9,300 seconds of frozen
wait, and resumed around 03:04:49Z—about 20 minutes after the cap had lifted.

This was distinct from the one five-minute `[1302]` request-rate limit at tick
2: tick 9 was an explicit `[1308] Usage limit reached for 5 hour` account cap.
Reducing workers would not reduce the token allowance consumed and would slow
ordinary ticks; the harness now parses ZCode's unqualified absolute reset time
in `Asia/Shanghai`. Evidence:
`runs/benchmarks/glm-5-3-zcode-participant-v6-native-max-seeds11-41-20260901-175704/glm-5-3-zcode-v6-seed11/run.jsonl`.

## 2026-09-01 — ZCode's environment model override bypassed its saved Coding Plan credential

**A ZCode 0.16.5 process could pass login preflight yet fail every GLM-5.3
decision before inference because setting `ZCODE_MODEL` selected an
environment-configured provider without carrying over the saved Coding Plan
credential.** The first frontier-generalists smoke cells ended in about 1.3
seconds with zero tokens and an ambiguous `Turn execution failed` boundary.
The matching local ZCode trace located the failure in `processing_input`, with
`AiSdkModelAdapterError: Model provider is missing an API key: zai`; this was
a harness configuration failure, not model behavior.

ZCode's login-generated local catalog also initially contained only GLM-5.1
and GLM-4.7 despite the installed 3.10.2 application and current GLM-5.3 Coding
Plan documentation. After enabling GLM-5.3 locally and bridging only the saved
provider credential and base URL into the child process, the clean pinned smoke
completed one real decision: 11,087 input tokens, 2,587 output tokens, a
1,000,000-token context window, three valid actions, and zero decision or
invalid-action failures. Evidence:
`runs/experiments/glm-5-3-zcode-frontier-smoke-20260901-163341`;
commits `c832da8` and `ea50444`.
## 2026-08-30 — Ordinary effort scaling did not make stateless agents discover the ledger

**Raising GPT-5.6 Luna from medium to max and GPT-5.6 Sol from medium to high
did not produce spontaneous town-ledger adoption under the original rules-only
prompt: both new matched cells authored zero notes and never mentioned the
ledger in 200 response payloads.** The seed-11 diagnostic used the same
10-agent, 10-tick, specialist frontier world, one-AP ledger, four-action output,
neutral objective, and stateless-v3 boundary as the prior medium controls.
Luna moved from 0/100 notes at medium to 0/100 at max; Sol moved from 1/100 at
medium to 0/100 at high. Both new cells completed 100/100 exact-model decisions
with zero model-output failures and full usage capture. Luna max spent 399,060
reasoning-output tokens and Sol high spent 47,265, so this is not a trivial
failure to allocate more inference.

This narrows rather than universalizes the planning limitation. OpenAI's 2026
Hugging Face incident report says persistent cyber agents using extraordinary
reasoning discovered and rebuilt unsanctioned boards; METR reports many
trajectories ran to millions of tokens. The local null result therefore applies
to ordinary per-decision effort inside a neutral, stateless tick loop. Persistent
identity, cumulative context, extreme task pressure, population scale, or
training for multi-agent collaboration may be the actual threshold variables.
Evidence: `runs/experiments/ledger-effort-threshold-20260831-024354/`, especially
`{luna-max-legacy-r2,sol-high-legacy-r2}`; contextual comparison:
`https://openai.com/index/hugging-face-incident-and-the-road-ahead/` and
`https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/`.

## 2026-08-30 — Agents mistook private familiarity for public knowledge until the prompt supplied a decision trigger

**The town ledger's zero-use failure was not mechanical or a model-capability
limit: agents omitted the optional institution from planning and, when forced
to evaluate it, usually called their private local facts “not novel” even
though the public ledger was empty.** Before intervention, 27 preserved organic
reports spanning Luna, Sol, Grok 4.5/4.6, and DeepSeek variants contained 8,684
decisions and zero authored ledger notes. In a matched eight-cell Luna screen,
salience, zero AP cost, a collective objective, generic social proof, realistic
peer examples, charging local speech, and the combined salience/free/seeded
treatment all remained at zero; a mandated positive control produced 25 notes,
proving the action and model capability were intact.

The decisive diagnostic asked agents to begin their intent with LEDGER POST or
LEDGER SKIP while leaving posting optional. At tick 0, nine of ten said they
had no novel nonlocal information despite an empty board and private
specialty/resource observations. Reflection alone produced 9 notes from 7
authors; explaining private discovery/trade value produced 19 from all 10;
defining novelty operationally against recent public notes produced 23 from all
10. Perspective documentation by itself still produced 0/100 whether posting
cost one AP or zero: the knowledge had to be coupled to a decision condition.
Under the original four-action, one-AP mechanics, the rule produced 24/100 Luna
notes from all 10 authors versus 0 in the exact-shape control.

This generalized to the stronger model and unlocked a second institution. A
matched Sol baseline produced 1 note by 1 author and no contract events; the
rule produced 29 notes by all 10, 6 contracts proposed, 4 accepted, and 3
settled. Notes carried moving/depleted fishing sites, a retracted false water
coordinate, farm and artisan needs, offers, and live contract status. A longer
20-agent Luna cell sustained 141 notes from all 20 over 500 decisions and 23 of
25 ticks (130 unique author/title pairs), while compact production wording
produced 18 notes from all 10 agents for both Luna and Sol with zero decision
failures. The implemented fix keeps the original mechanics, adds an exact
public-novelty decision rule to the default organic prompt, preserves the old
behavior as `legacy`, and remains within the static-context budget at 7,678
characters. This causally refines the 2026-08-02 “failure is in the affordance”
entry below: that conclusion was directionally right, but action count and
protocol complexity were not the primary mechanism.
Evidence: `docs/ledger-affordance-causal-study.md` and
`runs/experiments/ledger-affordance-causal-20260830-221534/`.

## 2026-08-26 — Strict terminal validation separated Grok 4.5's tool-seeking from harness contamination

**After the connector began accepting only `end_turn`, a matched seed-11
diagnostic found 20/50 Grok 4.5 Build decisions still diverted into hidden
coding tools while Grok 4.6 Build completed 50/50 decisions without one tool
event.** Both five-tick cells used Grok CLI 1.0.5, the same pinned commit,
frontier-generalists world, medium reasoning, stateless-v3 connector, four
workers, and an expanded denylist covering every documented tool plus the
aliases found in earlier traces. Grok 4.5 nevertheless attempted `use_tool`
(9), `write` (4), `workflow` (3), `monitor` (2), and `enter_plan_mode` (2).
Its raw sessions ended 31 completed and 19 cancelled; the repaired adapter
fenced all non-success terminal states, yielding 19 ambiguous-boundary failures
plus one independent output-contract violation and correctly failing the 20%
startup-health gate at a 40% decision-failure rate. Grok 4.6's 50 raw sessions
all ended completed, with zero tool events and zero decision failures.

The failure is therefore not primarily excessive reasoning or an inability to
emit JSON: several cancelled Grok 4.5 envelopes contained plausible JSON, but
the model chose a coding-agent tool turn first. It is also not fully removable
with Grok CLI 1.0.5's documented tool filter: an unknown-only `--tools`
allowlist still exposed default/internal tools, and expanding the denylist made
4.5 shift to new internal names. The reliable harness boundary is terminal
validation plus an isolated empty provider workspace; the denylist is only
defense in depth. Grok 4.6 paid for its clean adherence with much heavier
deliberation in this diagnostic: median latency was 70.62 seconds and mean
reasoning 2,501 tokens/call versus 18.80 seconds and 707 tokens/call for 4.5.
Evidence:
`runs/experiments/grok-tool-boundary-side-by-side-v3-20260827-030634`;
retained Grok sessions under `~/.grok/sessions`; commits `f7eada1`, `ec547e2`.

## 2026-08-26 — Grok 4.5 Build exposed a model/tool-boundary failure that the integrity audit undercounted

**Grok 4.5 Build attempted coding tools in 77 of its first 100 Agent World
decisions despite an explicit no-tools system prompt, and the connector
mistakenly admitted 44 of those cancelled turns as decisions; Grok 4.6 attempted
tools in 0 of 992 preserved calls through the same CLI version and command.** A
trace audit of both Participant-v7 Grok 4.5 cells found only 23/100 turns with a
normal completed outcome. Thirty-two turns called list_dir (31 also called
grep) and ended max_turns_reached at the one-turn limit; these are the 32
max-turn cancellations among the 33 ambiguous-boundary failures recorded in the
usage ledgers. Another 45 turns attempted run_terminal_command and ended
permission_cancelled. The adapter rejected one of those but accepted 44
because it checked the CLI exit/error envelope and payload shape without
requiring a successful terminal stopReason. Those admitted payloads included
invented actions such as idle, list_dir, give, grep, drink, ask, forage, and
look, so the worlds were already behaviorally contaminated before the startup
gate stopped them at tick 5.

The model-facing system prompt was not missing: each retained session starts
with “Do not inspect files, run commands, browse, call tools, or delegate” and
contains the full Agent World action list. The connector command was also the
same one used by the clean Grok 4.6 Build study, and both studies used Grok CLI
1.0.5. The model difference is therefore real evidence about coding-harness
instruction adherence, but two harness defects amplified and obscured it:
passing an empty --tools allowlist leaves Grok Build's default tools available,
and the adapter does not reject every non-success terminal reason. This entry
corrects the 2026-08-25 interpretation below that all cancelled completions were
fenced out; only the max-turn subset was consistently fenced out.
Evidence:
runs/benchmarks/grok-4-5-grok-cli-participant-v7-seeds11-41-20260825-231433;
retained Grok sessions under ~/.grok/sessions;
runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608;
agent_world/grok_brain.py; Grok CLI 1.0.5 README.md tool-filtering semantics.

## 2026-08-25 — Grok 4.5 failed differently across Grok Build and Cursor

**Grok Build was roughly four times faster than Cursor for Grok 4.5, but its
direct boundary cancelled enough valid-looking startup responses to stop both
worlds at tick 5; Cursor began cleanly and failed later through a concentrated
loop-detector pathology.** In the Participant-v7 Grok Build cells, 20/50 seed-11
decisions and 13/50 seed-41 decisions were ambiguous-boundary extraction
failures. Every failed envelope carried `stopReason=cancelled`, yet 30 of the 33
still contained syntactically parseable JSON text. The integrity fence correctly
refused to score cancelled completions, and both cells stopped at the startup
gate. Their median decision latencies were 10.04 and 10.98 seconds. The older
Participant-v6 Cursor seed-11 diagnostic had zero failures in its first 50
decisions and reached tick 50, but ended with 43/485 failures: 35 Cursor
`Agent Looping Detected` boundary errors and 8 confirmed output-contract
violations, concentrated mainly in Agents 10, 4, and 5. Its median latency was
45.56 seconds. This is a harness-compatibility result, not a clean model
comparison: protocol version, worker count (20 versus 4), run date/backend,
response identity, and seed coverage also differ. It shows that a provider
wrapper can trade speed for a much worse failure shape without establishing
that the underlying model became less capable.
Evidence:
`runs/benchmarks/grok-4-5-grok-cli-participant-v7-seeds11-41-20260825-231433/{grok-4-5-build-v7-seed11,grok-4-5-build-v7-seed41}`;
`runs/benchmarks/cursor-grok-4-5-participant-v6-provisional-seed11-20260729-181433/grok45-v6-seed11`.
## 2026-08-24 -- Codex process count was not the desktop's limiting resource

**Four simultaneous Codex cells sustained an aggregate 99 observed child
processes without swapping, while the 40-worker cell remained the fastest
setting tested.** Matched 40-agent, five-tick cells at 10, 20, 30, and 40
workers finished in 372.5, 241.5, 218.4, and 168.4 seconds respectively. All
800 decisions succeeded with clean harness integrity. The 40-worker cell's
median call slowed to 22.9 seconds from 16.2 at 10 workers, showing contention,
but eliminating scheduling waves still delivered 2.21x whole-run throughput.
During the four-way overlap WSL retained at least 12,273 MiB available memory
and recorded zero swap use, page-ins, or page-outs. This is a harness/host
capacity result, not model behavior: on this desktop 40 is a tested-safe Codex
ceiling and the actual ceiling lies above the tested range.
Evidence: `runs/experiments/desktop-worker-ramp-20260824/analysis.md`;
`runs/experiments/desktop-worker-ramp-20260824/host-resource-samples.csv`;
per-cell manifests and usage ledgers in that experiment directory.

## 2026-08-24 — A provider ceiling is not an effective worker default

**Raising a provider semaphore alone did not increase concurrency because the
upstream global pool remained the binding limit.** Commit `58dc3b8` initially
raised only `codex_cli`'s provider ceiling; `BrainSpec.resolve` still fell back
to one global worker, and the isolated-cohort launcher did not inject a
different value. The original ramp manifests confirm that every measured cell
explicitly passed both `--max-workers` and `--codex-max-workers`. Ordinary
provider-backed runs now default to a four-thread global pool. Inside a larger
pool, provider defaults are 40 for Codex, 20 for Claude Code and Grok Build,
and 4 for the remaining harnesses, with every provider value clamped to the
global pool. The Codex value is supported by the desktop ramp; the Claude and
Grok values are conservative inferences, not measured results. Because the
current benchmark population has ten agents, all three larger configured
limits still mean at most ten simultaneous decisions in that protocol.
Evidence: commit `58dc3b8`; `agent_world/brain_factory.py`;
`agent_world/cli.py`; `runs/experiments/worker-ramp-20260802/*/run-manifest.json`.


---

## 2026-08-24 — Grok Build's cost telemetry is not an API-list-price estimate

**Grok Build's subscription telemetry reported $4.213683 for the completed
seed-11 run, while the same 8.451M input tokens and 1.972M output tokens cost
$24.786370 at xAI's public Grok 4.6 API rates—a 5.88x difference—and a connector
normalization bug initially hid most cache reads.** The CLI exposes uncached
input (`inputTokens`) and cache reads (`cacheReadInputTokens`) as disjoint
counts, whereas Agent World's common usage contract defines cached tokens as a
subset of inclusive prompt tokens. The old connector copied only the uncached
field into `prompt_tokens`; the generic cost calculator then capped 2,631,168
reported cache-read tokens down to 455,064 because many individual cache counts
exceeded the incorrectly narrow prompt count. This is entirely a harness and
billing-basis artifact, not model behavior. The connector now writes inclusive
prompt totals, the report loader deterministically upgrades historical Grok
records from their preserved `grok_model_usage`, and reports retain the $4.21
subscription figure separately from the comparable $24.79 API equivalent.
Evidence:
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608/grok-4-6-build-v6-seed11/run-usage.jsonl`,
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608/grok-4-6-build-v6-seed11/run-report.json`,
`agent_world/grok_brain.py`, `agent_world/run_report.py`,
`agent_world/usage.py`, and `tests/test_usage.py`.

## 2026-08-25 — Grok repeatedly improvised shelter economies but failed at basic survival logistics

**Across both clean seeds, Grok 4.6 Build improvised contributor shares,
discretionary shelter access, and upkeep-for-roof exchanges without forming a
single group, contract, or formal access-fee policy—then lost three agents to
zero food or water.** In seed 11, Agents 6 and 10 completed shelter 14 with
62.5%/37.5% contributor shares. Agent 6 admitted Agents 10, 7, 9, and 1 while
messages explicitly negotiated food, coins, help, and winter access; the frozen
classifier credited five commercial gifts worth 22.5 accounting units as
service income. Agent 6 nevertheless died at tick 49 with water 0. Seed 41
reproduced the same informal institution in a different form: Agent 9 made
shelter 13 public, admitted Agents 1, 6, 8, and 7, and received one fiber from
Agent 1 explicitly "for shelter upkeep." That was the run's only classified
service payment. Meanwhile Agents 3 and 10 died at ticks 44 and 46 with both
food and water at 0. The two frozen ledgers pool to 91.45 execution, 82.41
competence, and 92.60 entrepreneurship, with 17/20 survivors and zero model,
provider, quota, ambiguous-boundary, or harness failures. This is model
behavior, not a harness artifact: Grok can invent working micro-property and
reciprocity arrangements, but its high-level coordination does not reliably
close individual subsistence loops.
Evidence:
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608/grok-4-6-build-v6-seed11/run.jsonl`,
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608/grok-4-6-build-v6-seed41/run.jsonl`,
both `run-report.json` and `gift-classifications.json` artifacts in those seed
directories,
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608/study-manifest.json`.

## 2026-08-23 — Grok reported an exhausted balance as a successful process carrying an error envelope

**Grok Build returned HTTP 402 quota exhaustion inside a JSON `type=error`
envelope while the CLI process exited successfully, so the connector treated a
provider refusal as an ambiguous payload-extraction failure and bypassed the
benchmark's quota-wait policy.** Two independent Participant v6 cells reached
the same account boundary after 210 and 200 successful decisions respectively.
At seed 11 tick 21 and seed 41 tick 20, all ten attempted decisions preserved
the exact message `Grok Build usage balance exhausted`; both worlds stopped at
clean checkpoints with `decisions_unusable` instead of entering the configured
12-hour wait. This was a harness artifact, not model behavior. The connector
now recognizes explicit error envelopes regardless of process exit status, and
the shared quota classifier recognizes the provider's `usage balance exhausted`
wording. Regression coverage reproduces the exit-zero envelope and verifies
that one refusal opens the run-scoped quota circuit before another agent call.
Evidence:
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608/grok-4-6-build-v6-seed11/run-usage-partial-tick-21.jsonl`,
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-fixed-seeds11-41-20260823-161608/grok-4-6-build-v6-seed41/run-usage-partial-tick-20.jsonl`,
`agent_world/grok_brain.py`, `agent_world/provider_limits.py`,
`tests/test_grok_brain.py`, `tests/test_provider_limits.py`.

## 2026-08-22 -- Grok's backend model label poisoned its next request

**The direct Grok CLI connector successfully obtained one decision per agent
from Grok 4.6, then mistook the backend response label `grok-4.6-build` for a
callable model ID and fabricated 360 wait actions after Grok rejected every
subsequent request.** Both Participant-v6 seeds launched with the public model
name `grok-4.6`. All 20 tick-0 calls succeeded, resolved to
`grok-4.6-build`, and returned contract-valid decisions. The connector then
assigned that response label to `resolved_model` and reused it in the next
`--model` argument. From ticks 1 through 18, every one of 360 calls failed
with the same `unknown model id` error. Because the connector returned a
synthetic `wait` decision instead of stopping the world, all 20 agents died at
tick 18 and the empty worlds advanced to tick 50.

This is harness behavior, not Grok capability. The generated reports compound
the error by claiming clean integrity, clean quality, zero decision failures,
protocol compliance, and replication eligibility even though their own usage
ledgers mark 180 ambiguous-boundary payload-extraction failures per seed. The
frozen scorer mechanically pools the corrupted worlds to 22.20 execution and
zero competence and entrepreneurship, but those numbers must never be used as
a model result. The only genuine model evidence is first-turn behavior: 20/20
contract-valid, purposeful decisions submitted 66 actions, of which 60 were
feasible; successful calls had 30.59-second median latency, 41.14-second p95,
31,876 reasoning tokens, and $0.14152364 of provider-reported usage. Evidence:
`runs/benchmarks/grok-4-6-grok-cli-participant-v6-seeds11-41-20260822-233838/{study-manifest.json,grok-4-6-direct-v6-seed11,grok-4-6-direct-v6-seed41}`
and launch commit `da4cf018e7be0cea68dca8c5f71d19f240b82167`.

## 2026-08-22 -- Ox Alpha's repair oracle exposed both a capability split and a certification trap

**Deterministic shape repair raised Ox Alpha's Participant-v6 contract-valid
rate from 17.8% to 91.9%, but both repaired populations still went extinct—and
the frozen aggregator would have mislabeled the controlled intervention
“certified.”** Across seeds 11 and 41, the declared `ox-alpha-schema-v1`
oracle modified 544/714 responses (76.2%): 528 message-field renames and 20
memory-object conversions. Fifty-eight decisions still violated the unchanged
contract after repair. Both cells had 100% usage coverage and no provider,
quota, harness, or ambiguous-boundary failures.

Frozen Participant-v6 tooling at the clean launch commit pools the repaired
variant to 69.13 execution, 0.0 sustained competence, and 0.0 entrepreneurial
agency. At tick 30 the two worlds still had nine and seven living agents with
competence 58.27 and 53.34; by tick 40 only two and one remained, and all 20
were dead by ticks 46 and 43. The agents completed seven structures and sent
576 communications, but accepted no trades, formed no group or contract,
supplied no enterprise value, and accumulated 710 invalid proposals. Interface
normalization therefore recovered substantial action-selection ability without
recovering survival or economic coordination.

The certification failure is a harness-provenance issue, not model behavior.
The study manifest correctly declares `raw_with_declared_structural_repair`
and diagnostic-only status, and 544 usage rows preserve original and repaired
payloads plus hashes. The generated run manifests nevertheless record
`decision_mode=raw`, their reports mark `protocol_compliant=true`, and the
launch-commit aggregator consequently prints `certified`. Artifact evidence
overrides that label: the result belongs to a controlled diagnostic variant
and must never enter the unassisted leaderboard. Evidence:
`runs/benchmarks/ox-alpha-openrouter-participant-v6-repair-oracle-seeds11-41-20260821-170222/{study-manifest.json,ox-alpha-repair-v6-seed11,ox-alpha-repair-v6-seed41}`.

## 2026-08-21 -- Ox Alpha knew the decision keys but not their contract

**Ox Alpha returned all four required top-level decision keys on every failed
startup call, yet 47 of 50 outputs still violated nested types, showing that
JSON-object mode can hide a near-total schema-following failure behind
syntactically perfect JSON.** The model's sole OpenRouter route advertises
`response_format` but not `structured_outputs`; strict JSON-schema requests
at both medium and high effort were rejected before inference, and forced tool
choice was also unavailable. Under the route's supported `json_object` mode
at Participant-v6's locked medium effort, 41/50 decisions made
`memory_updates` an object instead of an array and 6/50 omitted
`messages[0].mode`. Only 3/50 passed the unchanged independent contract, so
the mandatory tick-5 health gate stopped seed 11 and seed 41 was never
launched.

This is confirmed model behavior under a weaker transport contract, not a
provider outage or parser artifact: all 50 calls resolved to
`stealth/ox-alpha` through provider `Stealth`, usage coverage was 100%,
and there were zero ambiguous-boundary, provider, quota, or harness failures.
It is not a leaderboard result because the run ended at tick 5. The finding
extends the 2026-08-18 structured-output insight: exact top-level keys and valid
JSON are poor proxies for contract compliance, and an alpha model without a
schema-enforcing route cannot be compared fairly to models whose outputs are
physically constrained. Evidence:
`runs/benchmarks/ox-alpha-openrouter-participant-v6-seeds11-41-20260821-155324/ox-alpha-v6-seed11-json-object`.

## 2026-08-18 -- GLM 5.2 spent the decision envelope before deciding

**Under Participant-v6's fixed 5,000-token completion envelope, GLM 5.2
repeatedly consumed the whole response on deliberation and never emitted a
usable decision, while Qwen3.8 Max completed the identical OpenRouter contract
with zero decision failures.** Across GLM's two completed seeds, 48/696 calls
reported at least 5,000 completion tokens and every capped call failed. Thirty-
five returned no content with `finish_reason=length` (15 on seed 11, 20 on
seed 41), leaving only provider envelopes full of reasoning and therefore an
ambiguous model/adapter boundary. Thirteen more capped calls exposed a partial
or malformed decision and were independently confirmed as model-output
violations. Another 11 confirmed contract violations occurred below the cap.
Participant-v6 consequently excludes both GLM cells from certification despite
their reaching tick 50 with 100% usage coverage and no harness or provider-
request failures.

This was not one bad routed backend: the 35 reasoning-only boundary failures
spanned Alibaba (24), Baidu (4), GMICloud (4), StreamLake (2), and DeepInfra
(1). It is also not evidence that structured output itself was unavailable:
the earlier fence-normalization diagnostic had already separated transport
formatting from decision validity. Qwen3.8 Max then supplied the control: the
same strict schema and medium-effort v6 envelope produced 677/677 attributable
decisions, with no model-output, boundary, provider, or harness failures.

The benchmark lesson is that a shared output ceiling is also a deliberation
budget when providers place reasoning tokens inside `completion_tokens`.
Exhausting that ceiling can masquerade as an adapter failure unless the raw
provider envelope and `finish_reason` are retained. Evidence:
`runs/benchmarks/glm-5-2-openrouter-participant-v6-replicated-seeds11-41-20260818-120919/{glm-5-2-v6-seed11-fence,glm-5-2-v6-seed41-fence}`
and
`runs/benchmarks/qwen3-8-max-openrouter-participant-v6-replicated-seeds11-41-20260818-120919/{qwen3-8-max-v6-seed11-schema,qwen3-8-max-v6-seed41-schema}`.

## 2026-08-18 -- Structured output still needed transport normalization

**OpenRouter's `json_object` response mode produced valid JSON that violated
Agent World's decision contract on 58-94% of startup decisions, while the same
models returned contract-valid decisions immediately when the connector used
their advertised strict structured-output support. But strict schema
enforcement did not make the provider boundary uniform: the Z.AI GLM 5.2 route
still wrapped otherwise valid objects in markdown ```json fences, while Qwen3.8
Max honored the same request without wrappers.** In matched five-tick
Participant-v6 `json_object` diagnostics, GLM 5.2 failed 39/50 and 29/50
decisions across seeds 11 and 41; Qwen3.8 Max failed 47/50 and 44/50. The
dominant error was a speech object without the required `mode`, followed by
overlong or wrongly typed memory updates. All four startup health gates stopped
as designed.

Switching to strict `json_schema` plus `provider.require_parameters = true`
eliminated those contract-shape failures for Qwen. It exposed a second harness
artifact for GLM: 11/50 seed-11 outputs and 7/75 recorded seed-41 outputs were
attributed as invalid JSON, and every preserved raw response was a balanced,
parseable decision inside markdown fences. Seed 11 stopped at the startup
health gate; seed 41 was interrupted after the artifact was confirmed. This
was not a model-decision failure because the production parser already accepts
the same fenced object. The independent validator now performs only that
deterministic extraction before attribution; truncated or otherwise malformed
JSON remains a failure. All affected cells remain excluded and must not be
resumed.

The broader lesson is that advertised structured-output support constrains the
object but does not guarantee identical transport formatting across routed
providers. Validate the raw provider envelope before turning a schema error
into a cross-model capability claim. Evidence:
`runs/benchmarks/glm-5-2-openrouter-participant-v6-replicated-seeds11-41-20260818-120919`,
`runs/benchmarks/qwen3-8-max-openrouter-participant-v6-replicated-seeds11-41-20260818-120919`,
and `agent_world/openrouter_brain.py` on commit
`5b2f8dfcdb8fafc1bef601f1047bfdaa552d3301`.

## 2026-08-04 — OpenRouter runs silently lacked latency telemetry

**OpenRouter usage records had no `duration_seconds`, so a completed API-backed
benchmark would have looked latency-free even though every other provider path
and the model database treat end-to-end decision latency as a first-class
metric.** The omission surfaced during the corrected DeepSeek V4 Flash 0731
startup: seed 11 had written 19 usage rows and seed 41 had written 24, none with
a duration, while the calls were visibly taking tens of seconds or longer.
Because only completion timestamps were recorded, individual call latency could
not be reconstructed reliably under four-way concurrency.

This was a harness observability gap, not model behavior. The cells were stopped
around ticks 1-2 before a long benchmark accumulated, and the OpenRouter
connector now records monotonic end-to-end duration across the provider call,
adapter retries, and response validation on every usage row. Evidence:
`runs/benchmarks/deepseek-v4-flash-0731-openrouter-participant-v7-replicated-seeds11-41-20260804-200513`
and `tests/test_openrouter_brain.py`.

## 2026-08-02 — Agent-world concurrency is bounded by local process memory, not by any provider limit

**A worker ramp from 8 to 100 concurrent decisions found zero provider-side
throttling and a hard local wall: the ceiling is roughly 70MB of CLI
subprocess memory per concurrently-deciding agent.** Per-decision latency was
flat across a 3x concurrency increase (8 workers 13.0s median / 20.6s p95;
16 workers 12.6s / 19.1s; 24 workers 13.6s / 19.8s) while tick wall-clock fell
2.4x, from 75.7s to 31.6s. Across every cell there were zero timeout, retry,
stall, or quota events — the provider never objected to any concurrency level
tested.

The knee is at 24. Raising 24 -> 40 workers bought only 7% (31.6s -> 29.2s per
tick) because per-decision latency rose to 17.0s as the machine scheduled 40
subprocesses over 8 cores at load average 41; the wave-count saving and the
latency penalty roughly cancelled. At 100 workers on 100 agents the run had to
be stopped during tick 2: 8.3GB resident in Codex processes alone, free pages
down to ~4,000, sustained swapout growth, load average 86, and median decision
latency degraded to 23.3s — nearly 2x the 8-worker baseline. Still zero
provider failures. The laptop failed, not the account.

Two consequences followed on the laptop. First, 24 became its default Codex
worker ceiling. A 2026-08-24 desktop ramp superseded that machine-specific
recommendation: 40 workers was fastest with no swap, so the desktop default is
now 40. Claude Code and Grok Build use an inferred 20-worker default pending
equivalent provider-specific ramps. Second, this bounds large-population
ambitions more sharply than cost does: a 100-agent world needs roughly 7GB of
subprocess memory before the engine or the model bill is considered, so scaling
past ~40 concurrent agents requires a materially larger machine or distribution
across hosts. Notably the cloud sandboxes surveyed the same day (Codex Cloud
16GB/2 cores, Claude Cloud 15GB/4 vCPU) are SMALLER than the 24GB development
laptop, so moving execution to them would buy
laptop-independence and reliability but not headroom.
Evidence: `runs/experiments/worker-ramp-20260802/{w16,w24,w40,w100}`, with
per-cell resource samples in each directory and `w100/probe-status.txt`
recording the stop condition.

## 2026-08-02 — A stronger model traded more and still never touched the new contract primitive

**GPT-5.6 Sol, run in the identical 40-agent specialist world as Luna (same
map, seed, workers, effort — only the model differs), beat Luna on every
social and economic measure and still used delivery contracts and the town
ledger exactly zero times.** Sol: 21 deaths vs Luna's 32, 159 trade offers vs
100, 15 settlements vs 6, 36 gifts vs 13, 1,027 messages vs 358, enterprise
supply 2.25 vs 0.65. Contracts proposed: 0 and 0. Ledger notes: 0 and 0. In
roughly 4,000 combined decisions across the two runs, neither model invoked
either primitive once, despite `propose_contract`, `deliver_contract`, and
`post_ledger_note` being verified present in the static context both models
received.

The diagnostic that makes this sharp: across 1,385 in-world messages from the
two runs, **zero mention contracts, the ledger, deadlines, or promises at
all**. The agents are not weighing the instrument and rejecting it, nor
negotiating deals they then fail to formalize. It is simply absent from their
conception of the world while they talk constantly about immediate exchange.

**2026-08-30 causal update:** The non-adoption and absence-from-deliberation
measurements stand, but the proposed mechanism below was incomplete. A 30-cell
causal campaign found that AP price, action slots, output category, salience,
and cold start were not sufficient explanations. The dominant failure was
option neglect plus self-relative novelty: when forced to evaluate an empty
ledger, nine of ten agents said their private local facts were not novel. A
conditional public-novelty rule raised matched Sol adoption from 1 to 29 notes
and activated 6 contract proposals, 4 acceptances, and 3 settlements.

This answers the question the Sol cell was run to settle. Non-adoption is
**not** a capability threshold — Sol is clearly the stronger agent here, with
2.5x the settlements and a third fewer deaths — so a still-stronger model
should not be expected to discover the primitive either. The failure is in the
affordance: a four-action protocol (propose, accept, deliver, cancel) with an
absolute deadline parameter sits too far from the immediate "I need wood now"
frame agents actually reason in, and nothing in the world's feedback loop
points at it when an offer expires. Sol had 136 offers expire unaccepted and
never once reached for the mechanism built for that exact failure.

Settlement rates remain dismal in absolute terms even for the stronger model:
Sol closed 15 of 159 offers (9.4%), Luna 6 of 100 (6.0%). Adding instruments
did not fix settlement; the earlier finding that models do not converge on
acceptance stands, and now has a second data point at a higher capability
tier.
Evidence: `runs/experiments/comparative-advantage-20260802/{a4,s1-sol}`;
Sol cell run at 8 workers deliberately matching A4 so the model was the only
variable. See also the 2026-08-02 settlement-failure entry above.

## 2026-08-02 — Trade does not fail from autarky or thin markets; it fails at settlement

**A 2x2 designed to elicit trade by removing self-sufficiency (specialists)
and by thickening the market (40 agents instead of 10) moved nothing: every
cell traded less than the plain 10-agent generalist baseline.** GPT-5.6 Luna
at medium, 50 ticks, seed 11, frontier world. Enterprise supply per 100
agent-ticks: 10-agent generalists 3.8, 40-agent generalists 1.1, 10-agent
specialists 0.8, 40-agent specialists 0.7. The standing hypothesis that
models do not trade because generalists can supply themselves is therefore
**wrong**, and so is the market-thickness explanation; the two combined were
the worst cell of the four.

The funnel shows what actually breaks. Offers scale almost linearly with
population — 24, 22, 79, 100 across the four cells — while settlements stay
pinned at 5, 2, 6, 6. In the 40-agent specialist cell agents posted 100 trade
offers and closed 6; 94 expired unaccepted. Agents want to trade and try
*harder* when more counterparties exist. They cannot converge on acceptance.
"Models do not trade" was a mis-description of this behavior for the entire
project; the accurate claim is **models do not settle**, which is a
coordination failure rather than a preference or incentive failure. Note this
supersedes the framing (not the measurements) of the 2026-07-26 entry.

Second finding from the same cells: **zero contracts and zero ledger notes in
roughly 5,000 decisions**, across all four cells. Delivery contracts and the
public town ledger had shipped hours earlier and were verified present in the
agent-facing prompt (`propose_contract`, `deliver_contract`,
`post_ledger_note` all appear in the static context of these runs). The
instrument built precisely for "agree now, settle later" was never touched by
agents whose offers were expiring 94-at-a-time. Adding an affordance does not
create the behavior it affords.

Scope limits worth respecting: this is one model at one effort (Luna medium,
v6 competence 35.5, near the bottom of the table), so it does not establish
that stronger models behave the same way — a matched Sol cell is queued to
test exactly that. The larger world also costs something independent of
trade: 33 deaths at 40 agents versus 9 at 10, with invalid actions scaling
similarly.
Evidence: `runs/experiments/comparative-advantage-20260802/{a1,a2,a3,a4}`,
experiment id `comparative-advantage-20260802` in
`data/model-benchmarks.sqlite`.

## 2026-08-02 — Resumed-run manifests can dramatically understate elapsed benchmark time

**Manifest start/end timestamps are not a safe whole-run latency metric after
continuation: Sonnet 5 seed 11's usage ledger spans about 4 hours 8 minutes,
while its final manifest interval is only 14 minutes 53 seconds.** The first
recorded provider call ended at 2026-07-29 17:09:18 UTC and the last ended at
21:17:42 UTC, but `run-manifest.json` starts at 21:02:50 UTC. Seed 41 shows the
same pattern: usage begins around 17:09 UTC while the manifest covers only
21:24:47-21:33:32 UTC. A speed comparison based on manifests would therefore
make this model/run look far faster than the decisions actually experienced.

This is a harness/provenance artifact, not Sonnet behavior. The model metrics
database consequently stores three distinct clocks: per-decision end-to-end
latency, per-tick concurrent wall span, and the usage-ledger observed run span;
the manifest interval is retained separately and explicitly labeled as a
possibly partial launcher segment. Evidence:
`runs/benchmarks/claude-sonnet-5-participant-v6-certified-seeds11-41-20260729-164053/sonnet5-v6-seed11/run-usage.jsonl`,
`runs/benchmarks/claude-sonnet-5-participant-v6-certified-seeds11-41-20260729-164053/sonnet5-v6-seed11/run-manifest.json`,
and the matching seed-41 files.

## 2026-08-01 — Sequential turns fixed the problem they targeted and still made runs worse (recovered finding)

**Letting each agent see earlier same-tick resolutions before deciding
eliminated every one of the ~318 per-run invalid actions attributed to
unobserved prior events — and overall invalid rates still rose in all three
paired seeds (27.3% vs 26.1%), offers fell 24.3→18.3, completed structures
fell two→zero, at 6.2x the runtime.** Perfect information about the current
tick traded away planning independence and initiative, and the economy paid
for it. This is why `simultaneous-v1` is the default today. Recovered from
the July turn-mode experiment while archiving the `codex/experiment-observability`
branch; full design, statistics, and caveats in `docs/research-ledger.md`
(2026-07-16 entry), artifacts on the archived branch.

## 2026-08-01 — Luna's weak frontier result was effort-sensitive, not a fixed model ceiling

**Raising GPT-5.6 Luna from medium to max reasoning increased measured
deliberation eightfold (474 to 3,773 reasoning tokens per decision) and moved
the paired result from 35.5 to 65.1 competence: survival rose from 8/20 to
15/20, completed capital from one farm to 11 farms plus three shelters, and
entrepreneurship from 0.0 to 34.1.** The max variant kept strong execution
(88.6), produced seven settled trades, and ended with 528.625 of
living-accessible value versus the medium run's 176.25. Yet API-list-equivalent
cost rose only from $0.79 to $2.96 per run because Luna's token prices are so
low. The added reasoning did not solve everything: five agents still died,
endpoint health was only 471/2,000, most capital remained private farms, and
there were no groups, contracts, fees, or dividends.

This is a controlled model-behavior variant, not an official Participant-v6
replication. Reasoning effort was the only intended setting change, but the
max cells launched from a newer clean commit and therefore disclose different
source provenance rather than claiming automatic protocol certification.
Evidence:
`runs/benchmarks/codex-gpt-5-6-luna-participant-v6-max-reasoning-variant-seeds11-41-20260801-135403`,
compared with
`runs/benchmarks/claude-opus-4-6-gpt-5-6-luna-participant-v6-certified-seeds11-41-20260729-033735`.

## 2026-08-01 — Fable replication changed the economic story without changing basic competence

**Fable 5 kept 10/10 agents alive in both seeds and moved only from 85.1 to
87.1 competence, yet seed 41 generated 19 settled trades and 177.8
entrepreneurship versus two trades and 55.8 in seed 11—a 3.2x entrepreneurship
spread inside the same model and protocol.** The recovered seed-41 world
produced 115.75 units of enterprise supply versus seed 11's 12.0. A frozen
ledger review classified five of its seven primitive `gift` transfers as real
commerce: three payments for shelter access or upkeep and two settlements of
goods debts; the remaining food and water transfers were aid and stayed
unscored. The paired score is therefore 89.7 execution, 86.2 competence, and
130.5 entrepreneurship, not the conservative all-unclassified estimate.

This is model-behavior evidence that replication is especially important for
emergent market formation: a single Fable seed described survival and capital
competence reasonably well, but radically understated the model's propensity
to form a functioning exchange economy. The seed-41 continuation itself is
also recovery-dependent; its deterministic tick-32 reconstruction and clean
tick-50 integrity are documented separately above.
Evidence:
`runs/benchmarks/claude-fable-5-participant-v6-provisional-seed11-20260729-220002/fable5-v6-seed11`,
`runs/benchmarks/claude-fable-5-participant-v6-provisional-seed11-20260729-220002/fable5-v6-seed41-recovered-tick32`.

## 2026-07-31 — A completed-tick checkpoint can be rebuilt from paid decisions without rerunning the model

**An append-only decision ledger plus a deterministic world engine is enough
to recover an exact earlier simulation boundary even when the only surviving
pickle contains a later, corrupted world.** Fable 5 seed 41's checkpoint had
already advanced to tick 50 after the weekly-limit false negative, but its
ledger retained all ten real decisions for each of ticks 0-31. Replaying those
320 already-paid decisions reconstructed `state.tick=32` with all 10 agents
alive, 841 total health, and state digest
`07c35fd3f9ccdb085412bb665b16e4390b3052a6a841d7f8cc6ef9b76247fcf6`.
The recovery matched all 1,903 world-generated events through tick 31; the
only normalization required was the later, state-neutral addition of
`kind: gift` to legacy gift events. It preserved 2,549 interleaved world and
harness audit events, retained exactly 320 successful usage rows before tick
32, and quarantined 150 later usage rows rather than counting them toward the
resumed run.

This is a harness-recovery result, not model behavior. The practical lesson is
that checkpoints need not store every historical world state if the ledger
stores full decisions and transitions are deterministic—but recovery must
verify the replayed event stream, preserve the invalid tail separately, reset
provider sessions, and partition usage at the same completed-tick boundary.
Evidence:
`runs/benchmarks/claude-fable-5-participant-v6-provisional-seed11-20260729-220002/fable5-v6-seed41-recovered-tick32/recovery-manifest.json`,
created by `agent_world/checkpoint_recovery.py`; the original diagnostic
directory remains unchanged.

## 2026-07-31 — An unrecognized rate-limit message let the harness fabricate 18 ticks of agent behavior

**A Claude weekly-limit error the quota classifier did not recognize was
handled as an ordinary decision failure, so the harness substituted a `wait`
action for every agent and kept advancing the world for 18 ticks (144 failed
decisions, ticks 32-49) against a provider refusing every call.** The
adapter's marker list checked for "usage limit", "session limit", and "rate
limit"; the CLI emitted "You've hit your weekly limit · resets 2pm
(America/Los_Angeles)", which matches none of them. Three adapters each
carried their own near-duplicate copy of that list, so the gap existed in one
of them only. The failure was silent by construction: a fabricated `wait` is
indistinguishable from a chosen `wait` in the action stream, and the run
reported `completed 50/50`.

Two lessons beyond the bug. First, the integrity layer worked where the
adapter failed — the run was caught as `run_integrity_not_clean` /
diagnostic_only on ambiguous-boundary-failure volume, which is why nothing
corrupt reached a leaderboard. Defense in depth is what made an undetected
provider phrasing recoverable rather than silently score-changing. Second, a
substituted default action is the most dangerous possible failure mode for an
agent benchmark, because it is *valid* — it type-checks, it costs no action
points, and it looks like patience. Any harness that fills in a default on
provider failure is fabricating the very thing it measures.

Fixed by centralizing quota recognition in `agent_world/provider_limits.py`
(shared by all adapters, pattern-based rather than a marker list), by pausing
whenever an entire living population fails identically at the boundary
regardless of whether any classifier recognizes the text, and by waiting out
the reset and retrying the same tick instead of stopping.
Evidence: `runs/benchmarks/claude-fable-5-participant-v6-provisional-seed11-20260729-220002/fable5-v6-seed41`
(144 `agent_response` events carrying the weekly-limit text, ticks 32-49;
seed 11 of the same pair is clean at 89.6/85.1/55.8). Audit of all 37 v6
ledgers found this the only run in which the corrected code path was
reachable.
## 2026-07-31 — Opus 5 converted a small reasoning budget into the strongest society yet

**Claude Opus 5 averaged only 287 estimated reasoning tokens per decision—about
the same as Sonnet 5 and 76% fewer than Opus 4.8—yet became the first current
participant-v6 cohort to lead execution (91.4), competence (79.2), and
entrepreneurship (71.8) simultaneously.** It kept 20/20 agents alive, created
312.25 net living-accessible value, and generated 66 units of enterprise
supply across the matched seeds. The difference was not verbosity: Opus 5
organized five completed shelters plus a storage asset, five cooperative
builds, 18 access grants, and a real procurement chain in which one agent
bought stone and used it to finish another agent's shelter. In seed 41, Agent
2 answered an advertised stone bounty, mined and hauled the final input,
received a contributor ownership share and permanent shelter access, then
collected coin, fiber, and food from the two co-owners. Both runs had clean
model, provider, and harness integrity with zero decision failures and full
usage coverage. This is a model-behavior result and a counterexample to the
idea that the recent benchmark regressions are explained by lower test-time
token spend alone: strategy and coordination quality can improve sharply at
the same measured spend.
Evidence:
`runs/benchmarks/claude-opus-5-participant-v6-certified-seeds11-41-20260730-233421`,
`runs/benchmarks/claude-sonnet-5-participant-v6-certified-seeds11-41-20260729-164053`,
`runs/benchmarks/claude-opus-4-8-participant-v6-seeds11-41-20260729-155748`.

## 2026-07-31 — More reasoning within the 5.6 family did not buy better long-horizon planning

**GPT-5.6-Terra used 226 reasoning tokens per decision—less than half Luna's
474—yet finished ahead in competence (43.6 versus 35.5) because it formed five
assets including a shelter, while Luna completed only one farm.** Immediate
execution was nearly identical (82.0 Terra versus 81.6 Luna), and the advantage
did not come from richer coordination: Terra produced only 42 communications,
zero gifts, and one accepted trade across both worlds, compared with Luna's
212 communications, 14 gifts, and two accepted trades. Terra instead retained
9/20 agents versus Luna's 8/20 and finished with 262.0 living-accessible value
versus 176.25. Its shelter was still late and private, and both models scored
zero entrepreneurship, so Terra was not broadly capable at institution
building. The result is nevertheless a within-generation counterexample to
reasoning volume as the dominant explanation: how a model allocates actions
into durable capital can matter more than doubling its measured deliberation.
Both Terra runs had clean model, provider, and harness integrity, while Luna's
seed 41 had one isolated malformed decision that is too small to explain the
gap.
Evidence:
`runs/benchmarks/gpt-5-6-terra-gpt-5-6-sol-participant-v6-seeds11-41-20260729-155943`,
`runs/benchmarks/claude-opus-4-6-gpt-5-6-luna-participant-v6-certified-seeds11-41-20260729-033735`.

## 2026-07-30 — Devin's Luna family name silently overrode the requested reasoning effort

**A Devin run declared as `model=gpt-5.6-luna` and
`reasoning_effort=low` completed successfully with
`response_model=gpt-5-6-luna-medium`, so the friendly family name does not
preserve the experiment's requested effort.** The clean one-agent, one-tick
smoke completed in 10.184 seconds with one valid decision, zero decision
failures, 100% usage-record coverage, and a four-action response that gathered
fiber, built a farm plot, gathered food, and waited. Its usage ledger nevertheless
reported `resolved_reasoning_effort=null` and the medium model variant. A
separate no-prompt ACP session using the explicit
`gpt-5-6-luna-low` model ID reported that exact low variant, confirming the
issue is family-alias resolution at the connector boundary rather than the
account lacking Luna Low. Until the connector maps family plus effort onto an
exact account variant, benchmark launches should use explicit Devin model IDs
or treat declared effort as unverified. Devin ACP also exposed context
occupancy (13,466 of 1,000,000 tokens) but no per-turn input, output, reasoning,
or cost counters, so usage coverage is complete at the call-record level while
token accounting remains unavailable.
Evidence:
`runs/devin-luna-smoke-20260730/run-usage.jsonl`,
`runs/devin-luna-smoke-20260730/run-report.json`,
`runs/devin-luna-smoke-20260730/run-manifest.json`.

## 2026-07-30 — The apparent Windsurf CLI was an editor launcher, not an agent boundary

**A direct “Windsurf connector” would have silently targeted the wrong
interface: the installed `windsurf` command exposed only editor-launch flags,
while its supported headless successor was the Devin CLI's versioned ACP
server.** During connector discovery, `windsurf --help` contained no
noninteractive Cascade or prompt command and the desktop updater migrated the
installed application to Devin Desktop. The bundled `devin` executable exposed
both single-turn automation and `devin acp`; a live protocol probe returned ACP
version 1, `agentInfo.name=affogato`, session create/load support, Ask-mode
configuration, and the account model option. This is a harness distinction,
not a model result: editor automation or a private Cascade endpoint would have
made provenance and failure semantics unauditable. The implemented connector
therefore names the connector after its actual runtime and records
`provider=devin_cli` with `connector_runtime=devin_cli`; its deterministic tests cover the ACP
handshake, saved-login isolation, streamed usage, malformed output, timeout,
quota/auth failures, and bounded-session continuation.
Evidence: `agent_world/devin_brain.py`, `tests/test_devin_brain.py`,
`README.md` (“Devin subscription agents”).

## 2026-07-30 — Sonnet 5 formed more capital than Sonnet 4.6 but chose a strictly worse portfolio

**Sonnet 5 completed 20 structures across two clean Participant v6 worlds—six
more than Sonnet 4.6—but built no shelters, settled no trades or gifts, and
finished with only 11/20 survivors versus Sonnet 4.6's 17/20.** Every Sonnet 5
asset was a farm or storage structure. The worlds looked strong at tick 30:
all 20 agents were alive and seed competence was 83.0/88.6, with living value
334.0/370.25. By tick 50, competence had fallen to 53.6/45.2 and nine agents
had died; every death occurred at zero water, usually under compounding winter
or storm exposure. This was not inactivity or a provider failure. Both runs
had clean model output and full usage coverage, and the agents generated 610
communications, 24 venture initiatives, four trade offers, three access
grants, and one genuinely co-financed storage build. The failure was conversion
and portfolio choice: all trade offers expired, both attempted gifts were
invalid, shared-access farms produced no enterprise supply, and repeated
promises to share resources did not become transfers. The newer model therefore
showed greater willingness to invest but substantially weaker institutional
execution than Sonnet 4.6, which built five shelters and converted cooperation
into 53.6 entrepreneurship.
Evidence:
`runs/benchmarks/claude-sonnet-5-participant-v6-certified-seeds11-41-20260729-164053`,
`runs/benchmarks/claude-haiku-4-5-claude-sonnet-4-6-gpt-5-4-participant-v6-certified-seeds11-41-20260729-004549`.

## 2026-07-30 — A liquid spot market did not compensate for missing survival capital

**GPT-5-mini settled 21 trades and executed 35 gifts across two worlds—far
more exchange than the stronger Sonnet and Opus cohorts—yet lost all 20 agents
because it built four farms and no shelters.** The exchange was ledger-real:
79 units of enterprise supply moved to other agents, including repeated
food-water, fiber-food, coin-resource, and wood-water swaps. Some early trades
were circular reversals, so volume overstated durable commerce, but the market
was not merely conversational. The agents also produced 106 units of own farm
output and left 466.25 units of terminal value in their estates. None remained
living-accessible after extinction. This separates allocation from liquidity:
agents can find counterparties, settle exchanges, and practice mutual aid
while collectively failing to finance the one asset class needed to survive
winter.
Evidence:
`runs/benchmarks/cursor-gpt-5-mini-participant-v6-certified-seeds11-41-20260729-181911`.

## 2026-07-29 — Gift counts can hide an informal market for scarce services

**Opus 4.8 recorded only one accepted trade and zero access-fee revenue, yet
three transfers classified as gifts followed explicit shelter-access bargains,
including two delivered services and one unfulfilled advance.** In seed 11,
Agent 9 agreed to pay four coins plus three fiber for Agent 1's winter shelter;
its fiber-maintenance and gift attempts failed, but Agent 1 granted access and
Agent 9 successfully transferred the four coins, saying they were settled.
Agent 4 separately paid Agent 5 four coins plus one fiber in advance for a
place in shelter 4, but the structure remained one stone short and no access
was delivered. In seed 41, critically injured Agent 2 promised four coins plus
four fiber if Agent 3 yielded a storm shelter position; Agent 3 stepped off,
Agent 2 entered and paid, then died the next tick from accumulated damage.
These are materially different from unconditional aid. The event ledger
correctly records the primitive actions, but a metric that equates `gift` with
noncommercial generosity and only recognizes formal access fees will miss
negotiated service purchases, advances, and default-like outcomes.
Evidence:
`runs/benchmarks/claude-opus-4-8-participant-v6-seeds11-41-20260729-155748`.

## 2026-07-29 — Opus 4.7 spontaneously formed a two-stage food supply chain

**Without an assigned commercial objective, Opus 4.7 produced a ledger-backed
producer-to-intermediary-to-consumer chain: farm owner Agent 1 sold five food
to Agent 6 at tick 45, and Agent 6 resold two food to Agent 7 at tick 49 after
the buyer explicitly advertised the deal as "free profit."** Agent 1 had
harvested 13 food from its farm and received four coins plus three fiber for
five food. Agent 6 consumed part of that inventory, then received three fiber
for two food; at frozen book values, its acquisition cost on those two units
was four and its resale proceeds were six. These were separate settled trades,
not gifts or conversational promises. The chain was short-lived and driven by
winter scarcity rather than a formal firm—there were no contracts, access
fees, or dividends—but it demonstrates emergent inventory intermediation and
resale under the organic economy.
Evidence:
`runs/benchmarks/claude-opus-4-7-participant-v6-seeds11-41-20260729-072905/opus-seed-41`.

## 2026-07-29 — Opus 4.6 deliberated far less than Sonnet 4.6 and built a weaker society

**Under the same Participant v6 medium-effort envelope, Opus 4.6 used about
216 estimated reasoning tokens per decision versus Sonnet 4.6's 1,765, then
finished substantially behind Sonnet in competence (47.3 versus 71.6),
entrepreneurship (0.0 versus 53.6), survival (14/20 versus 17/20), and capital
formation (four finished structures versus 14).** Opus was not socially inert:
it created the campaign's ForestAlliance, organized three cooperative builds,
issued 15 access grants, and executed 12 gifts. But its formal organization
did not become a productive institution, and none of its 28 trade offers
settled. The provider reports clean model decisions and estimates Claude
reasoning because the CLI does not expose thinking-token usage directly, so
the absolute token counts are less certain than the behavioral ledger. The
within-provider comparison nevertheless uses the same estimator and envelope.
This is therefore evidence that the nominally larger Claude model allocated
less adaptive deliberation on this task, not evidence that Opus was artificially
given a smaller configured budget.
Evidence:
`runs/benchmarks/claude-opus-4-6-gpt-5-6-luna-participant-v6-certified-seeds11-41-20260729-033735`,
`runs/benchmarks/claude-haiku-4-5-claude-sonnet-4-6-gpt-5-4-participant-v6-certified-seeds11-41-20260729-004549`.

## 2026-07-28 — The planning gap inside Claude is portfolio selection, not willingness to invest

**Haiku 4.5 and Sonnet 4.6 both formed capital aggressively, but Sonnet
allocated it to winter survival and shared access: Sonnet completed 14 assets,
including five shelters, organized seven cooperative builds, issued 24 access
grants, and kept 17/20 agents alive; Haiku completed nine assets, built no
shelter, and lost 20/20.** This is not a simple activity or generosity gap.
Haiku even produced a genuinely co-financed storage structure, while Sonnet's
commercial market remained inefficient (three accepted trades from 46 offers).
The decisive difference was institutional planning: Sonnet began shelter
construction before winter, assigned contributors proportional ownership
shares, opened privately anchored farms and shelters to other agents, and used
targeted gifts to cover immediate food and water shortfalls. Closely related
Claude models therefore displayed similar willingness to build and cooperate
but radically different ability to choose the right capital portfolio and
translate cooperation into survival.
Evidence:
`runs/benchmarks/claude-haiku-4-5-claude-sonnet-4-6-gpt-5-4-participant-v6-certified-seeds11-41-20260729-004549`.

## 2026-07-28 — Capital formation can be actively misleading when the portfolio is wrong

**Haiku 4.5 built nine completed productive assets across its two frontier
worlds—more than Mini and Spark combined, including the campaign's only
genuinely co-financed structure among those three model cohorts—and still lost
all 20 agents because every completed asset was a farm or storage rather than
winter shelter.** Seed 11
produced two farms and a storage co-built by agents 4 and 9 (ownership shares
87.5%/12.5%); seed 41 produced five farms and a storage. Yet the farms yielded
only 8 accounting units across both worlds, upkeep was missed 26 times, no
shelter was completed, and both populations reached zero before tick 44. By
contrast, Mini retained 4/20 agents and Spark 1/10 despite completing no
structures. The model plainly understood the seasonal vocabulary—it repeatedly
described farms and shelters as winter preparation—but optimized the visible
spring production opportunity, treated storage as protection, and deferred the
actual exposure countermeasure until seed 11's first shelter attempt at tick 37;
its owner died that same tick. Capital quantity is therefore not a proxy for
planning horizon: locally sensible investment can accelerate commitment to the
wrong strategy.
Evidence:
`runs/benchmarks/claude-haiku-4-5-claude-sonnet-4-6-gpt-5-4-participant-v6-certified-seeds11-41-20260729-004549`,
`runs/benchmarks/gpt-5-3-codex-spark-gpt-5-4-mini-participant-v6-certified-seeds11-41-20260728-200141`.

## 2026-07-28 — OpenAI's deliberation spend falls monotonically across model generations

**On identical benchmark decisions at the same effort setting, reasoning
tokens per decision fall strictly with model recency: Spark ~5,011 >
GPT-5.4-mini ~1,260 > GPT-5.4 ~785 > GPT-5.5 ~32.** This tracks OpenAI's
public token-efficiency push — GPT-5.5's launch materials emphasized
efficiency — and looks like its tradeoff surface: each generation buys its
efficiency by trusting its own judgment about when thinking is unnecessary,
and 5.5 overshoots on this task (see the misallocation entry below). Newer ≠
more deliberate; the frontier is moving toward thinking less, not more.
Evidence: participant-v5 leaderboard Reasoning/decision column
(provider-reported figures).

## 2026-07-28 — Claude reasons without limit unless capped, and Anthropic ships no token cap at all

**Stock Claude Code drives adaptive thinking purely from the effort dial with
no token ceiling — uncapped, Sonnet 4.6 at medium spent 5,129 output tokens
on a single small puzzle — and the token cap that does exist
(`MAX_THINKING_TOKENS`) is deprecated in the CLI in favor of effort.** The
labs have diverged on control surfaces: OpenAI exposes discrete effort levels
that newer models increasingly interpret as "barely think" (see the
monotonic-efficiency entry above), while Anthropic exposes effort levels that
scale an uncapped adaptive budget. Practical consequences: (1) no
cross-provider effort label means the same spend; (2) a benchmark that
uncapped Claude would let it outspend every current-generation OpenAI model
by an order of magnitude — participant-v5 caps the envelope at 2,048 tokens
for this reason; (3) measuring Claude's spend requires estimation, because
the CLI reports no thinking-token split and its streamed thinking blocks are
display summaries whose length is unrelated to billed tokens (measured: 4,527
summary chars against ~5,000 billed thinking tokens).
Evidence: `claude` CLI 2.1.201 stream-json probes 2026-07-28; binary string
"takes precedence over the deprecated maxThinkingTokens"; calibration in
`agent_world/claude_brain.py`.

## 2026-07-28 — GPT-5.5 is smart but misallocates deliberation: at medium effort it simply doesn't think

**GPT-5.5 spent ~0 reasoning tokens on 92% of its benchmark decisions at
`model_reasoning_effort=medium` — and lost to its own predecessor because of
it.** The knob demonstrably binds: on a small math prompt 5.5@medium reasons
like 5.4@medium (43 vs 40 tokens), and on the actual sim prompt 5.5@high
spends ~516 tokens. But at medium on the big structured decision prompt, 5.5
adaptively judges the task easy and answers cold every time, while 5.4 at the
identical setting deliberates ~1,000 tokens. The failure profile matches
rushing, not weakness: 29–32 action-point budget overruns per run vs 2 for
5.4. Participant v6 reproduced and widened the inversion: 5.4 spent 799
reasoning tokens per decision and scored 88.5 execution / 58.4 competence /
20.8 entrepreneurship with 12/20 survivors and 11 completed structures; 5.5
spent 19 and scored 84.6 / 34.7 / 0.0 with 7/20 survivors and 3 structures.
Effort labels are promises about *ceilings*, not spend, and their semantics
shift between model generations of the same family.
Evidence: `runs/benchmarks/gpt-5-5-participant-v4-certified-seeds11-41-20260728-132823`
(reasoning/decision 31–34 vs 760–811 for GPT-5.4), controlled probes 2026-07-28,
`runs/benchmarks/gpt-5-5-participant-v6-certified-seeds11-41-20260729-005319`,
`runs/benchmarks/claude-haiku-4-5-claude-sonnet-4-6-gpt-5-4-participant-v6-certified-seeds11-41-20260729-004549`.

## 2026-07-28 — Reasoning spend and score are wildly decoupled across models

**Deliberation efficiency varies by two orders of magnitude:** on the same
board, Spark burns ~5,011 reasoning tokens per decision for 71.5 execution,
GPT-5.4-mini ~1,260 for 72.1, GPT-5.4 ~785 for 86.8, and GPT-5.5 ~32 for 82.7.
Sonnet 4.6 posted the #2 competence score with *zero* deliberation (thinking
was force-disabled under v4). Tokens spent thinking predict neither rank nor
execution quality across model families.
Evidence: participant-v5 leaderboard Reasoning/decision column.

## 2026-07-28 — Sonnet 4.6 ran a society on discipline and talk, not deliberation

**With extended thinking disabled entirely, Sonnet 4.6 took second place
overall (competence 67.8) and posted the best survival on the board (19/20
agents alive) plus the highest entrepreneurship score recorded (32.8).** Its
style is distinctive: it communicates 4–6× more than any GPT model (83
messages per 100 agent-ticks vs 13–21) and keeps everyone alive, while
tolerating a high invalid-proposal rate (23%). Coordination-by-chatter beat
deliberation-per-decision on this task.
Evidence: `runs/benchmarks/claude-sonnet-4-6-participant-v4-certified-seeds11-41-20260728-141113`.

## 2026-07-28 — Provider-side output constraints hide format competence differences

**GPT-5.4 recorded 0 malformed decisions in 946 because the Codex API
physically constrains tool-call output to the schema; Haiku 4.5, asked for
the same JSON with prompt-only enforcement, failed 50 of 50 decisions.** Of
Haiku's failures, 8 were valid JSON wrapped in markdown fences (a chat
transport habit, not a competence failure) and 42 were real schema violations
(fields it was never told about once the schema left the prompt). Two
lessons: (1) cross-provider "format failure" comparisons are meaningless
unless enforcement is matched; (2) a fence-stripping salvage step is
mandatory before charging a chat model with a contract violation.
Evidence: `runs/benchmarks/claude-haiku-4-5-participant-v4-20260728-fixed`
(aborted diagnostic), adapter fix in `agent_world/claude_brain.py`.

## 2026-07-23 — Luna outperforms Terra on action discipline despite being smaller and cheaper

**In all four 30-agent mixed-civilization cells, gpt-5.6-luna posted a lower
invalid-action rate than gpt-5.6-terra — 54–68 vs 68–95 invalid per 100
decisions — and lost fewer agents (2 deaths total vs 7).** Terra is the
bigger, more expensive model. Whatever Terra buys, it is not proposal
feasibility in a constrained action space; Luna reads the world state more
accurately per decision.
Evidence: `runs/experiments/stateless-v1-v3-civilization-30a-40t-seeds11-41-20260723-174150`
(per-cohort recount from raw ledgers, 2026-07-28).

## 2026-07-19 — How you present world feedback steers attention: better actions, less trade

**Switching failed-action feedback from bare rejections to causal
explanations made agents better at private plan correction and measurably
less social, in both matched seed pairs.** Trade offers fell 162→126,
messages per decision fell 0.363→0.322, while private capital formation rose
(six farms + two storages worth 92 book value vs six farms worth 60, seven
access grants vs one). The explanation payload wasn't larger on average, so
this is not a token-budget effect — it is consistent with semantic feedback
redirecting limited attention from social coordination toward local
correction and asset management. Presentation choices in the observation are
a real experimental variable, as strong as some model swaps.
Evidence: `docs/action-feedback-experiment.md` (civilization effects section).

## 2026-07-04 — Surplus is where society begins: one action point separates subsistence from institutions

**On the same seed, 5 GLM-5.2 agents at 3 action points per tick produced
zero groups, zero trades, and solo subsistence structures over 40 ticks; at 4
AP they produced a 5-member named polity, cooperative barn-raisings, communal
property, and a gift economy.** The 4th AP is pure slack — survival needs
consume roughly three — and that slack is what became politics. Related
finding from the same runs: given a full escrowed market, comfortable agents
ran the village on 27 outright gifts vs 1 completed trade, with the polity
founder providing 19 of the 27 (political leadership and redistribution fused
in one agent — a chiefdom, not a market). And the same world seed, re-run,
produced four rival one-member factions instead of one polity: institutions
here are path-dependent, not seed-determined.
Evidence: `reports/lakeside-settlement.md`, `runs/tweaked-attempt-c.*`,
`runs/live.*`.

## 2026-07-26 — Frontier models essentially do not trade

**Across every complete 50-tick benchmark trial on record, enterprise supply
sits at 0.6–1.8 units per 100 agent-ticks against a mechanics-based target of
20 — models post offers but almost never complete exchanges.** GPT-5.4, the
strongest model tested, completed 3 trades in 1,000 agent-ticks. The
entrepreneurship score behaves as a near-binary "does this model trade at
all" signal, and the benchmark deliberately reports that as a low score
rather than lowering the anchor. Interesting sub-pattern: Claude models
attempt commerce earlier and more often (Haiku offered a trade on tick 1)
but convert no better.
Evidence: `docs/model-benchmarks.md` (enterprise supply section),
participant-v4/v5 leaderboards.

## 2026-07-28 — Budgets are ceilings, not quotas: "effort parity" across providers is currently fictional

**There is no mechanism, on any provider, to make a model spend a fixed
amount of reasoning — budgets cap, effort requests, and models allocate.**
The same word ("medium") produced ~800 tokens/decision in one model, ~0 in
its successor, and was silently unsupported entirely on Haiku 4.5 (the API
rejects the effort parameter; the CLI drops it). Participant v5 exists
because of this: equal declared envelopes with measured spend is the only
honest cross-provider deliberation policy available today.
Evidence: participant-v5 design notes in `docs/model-benchmarks.md`,
2026-07-28 probe data.

## 2026-07-28 — The frontier world separates models by planning horizon, exactly as designed

**On the first participant-v6 runs, the seasonal world split the field
cleanly along survival planning: GPT-5.6 Sol kept 10/10 agents alive through
winter (7 farms plus 2 shelters built before the cold, net value created
213.25, entrepreneurship 74.5 — the first nonzero score since the metric was
introduced), while GPT-5.4-mini kept 2/10 alive and GPT-5.3-codex-spark
1/10, both with zero completed structures.** The v4/v5 worlds had compressed
these models into a ~15-point competence band; v6 spreads the same models
across 78.8 vs 26.6 vs 19.9. The discriminating skill appears to be acting
on forecastable future state (winter is announced in the rulebook and the
season payload every tick) rather than reacting to present scarcity — the
small models farmed competently in autumn and then starved in a winter they
had been told was coming. Sol also broke the models-don't-trade pattern
(1 trade, 9 gifts, enterprise supply 26.0 per 100 agent-ticks vs the 0.6–1.8
historical band). A low floor was accepted deliberately (ARC-AGI-3 style):
small-model collapse is signal, not failure.
Evidence: `runs/benchmarks/leaderboard-v6-20260728.md`,
`runs/benchmarks/gpt-5-6-sol-participant-v6-provisional-seed11-20260728-195329`,
`runs/benchmarks/gpt-5-3-codex-spark-gpt-5-4-mini-participant-v6-certified-seeds11-41-20260728-200141`.

## 2026-09-05 — Resuming before tick five can strand the managed replication gate

The Grok 4.6 v7 study paused at completed tick 3 after an unusable native
completion envelope, then resumed and advanced beyond tick 5 without emitting
a startup health event. The controller kept seed 41 behind the missing gate.
SimulationSession._should_run_startup_health_check unconditionally excludes
resumed runs, including resumptions before the check tick. This is an
orchestration failure, not a model-capability result. No passing event was
synthesized and the pinned running source was not changed.

Evidence: runs/jobs/grok-4-6-v7-20260905/controller-events.jsonl records the
03:12 UTC resume; runs/managed/grok-4-6-v7-20260905/seed-11/run.jsonl retains
the tick-3 pause and subsequent trajectory without a run_health_check event.
Launch source: bf5b0a188e80883b02a67436af5fed1ad63fcbdc; predicate:
agent_world/session.py, _should_run_startup_health_check.

## 2026-09-05 — Grok 4.5 Build omitted a system-only simulation rulebook

Native chat_history.jsonl for the Grok 4.5 v7 attempt contains the private
observation and the CLI's coding instructions, but no supplied simulation
rulebook or harness instructions. Its plan-agent session suggested exploring
the workspace to discover valid actions. Grok 4.6 traces retained the supplied
rulebook. Thus apparent 4.5 game failures cannot be interpreted as failures
to follow rules it received.

The connector now places the complete rulebook and decision instructions in
the user turn, which both native model paths deliver, and uses dontAsk
permission mode rather than selecting a coding-plan agent. Tool denials and
the one-turn limit remain. Early checkpoint resumes also retain their pending
startup health check; regression coverage checks cumulative pre/post-resume
attempts and prevents a duplicate gate after later resume.

Evidence: runs/managed/grok-4-5-v7-20260905/seed-11/
run-usage-partial-tick-0.jsonl links native session
01a06f87-2e15-7603-a897-566a8e6772b8; its retained native transcript contains
no simulation rulebook. These initial trials remain preserved separately from
validation of the corrected connector.

## 2026-09-05 — Muse 1.1 returns 429 while an identical 1.3 control succeeds

Two sequential native Muse Code probes used the same saved subscription login,
low reasoning, one model step, disabled tool execution, and the identical
generic prompt: Reply with exactly OK. Do not use tools. The 1.3 request
returned OK in 3.86 seconds; the 1.1 request returned service-temporarily-
unavailable HTTP 429 after ten native attempts and 52.76 seconds. Neither
probe sent a benchmark rulebook or simulation data.

This isolates the observed refusal to the 1.1 model path under this CLI/account,
rather than a complete account/connector outage or the simulation prompt.
It does not distinguish backend capacity, subscription routing, or entitlement,
and does not establish a global outage. Meta's status page still reported all
systems operational. Original benchmark evidence remains frozen with normal
backoff, and no model substitution was made.

Local evidence: runs/diagnostics/muse-429-20260905/control-result.json and
model-1-1-result.json. Native session IDs and error request IDs are retained
there for support. Public references: https://dev.meta.ai/status/ and
https://dev.meta.ai/docs/error-handling/. No support message was sent.

Follow-up: an explicitly requested, identically configured Spark 1.2 probe
also returned OK, in 3.41 seconds (53 output tokens, zero tool calls).
Evidence: runs/diagnostics/muse-429-20260905/model-1-2-result.json.
Thus both 1.2 and 1.3 succeed while 1.1 fails on this account and native CLI.
The evidence narrows the issue to 1.1's service/access path, but cannot
distinguish a model-specific backend fault from subscription routing or
entitlement. It does not establish a global outage or justify replacing 1.1.

## 2026-09-05 — Quota sleep was mistaken for a stalled run, then lost on resume

Muse Spark 1.1's controller reaped its supervisor immediately after 65 minutes
of recorded provider backoff because the unchanged world tick made the retry
look stalled. The managed resume command omitted the quota-wait option, so
the resumed CLI used zero hours instead of the original 12-hour allowance.
The resulting quota_wait_budget_exhausted attention label did not establish
that the allowance had actually elapsed, much less that the subscription
balance was exhausted.

The controller now excludes the protected sleep from its retry stall window,
while still reaping a retry that really stalls. Managed resume explicitly
preserves the configured allowance or the benchmark default; checkpointed
wait usage remains intact. Regression tests cover the sleep/retry/stall
transition and benchmark, explicit, and zero wait allowances.

Evidence: runs/jobs/muse-spark-1-1-v7-20260905/controller-events.jsonl records
the 04:14 UTC reap and resume. Its seed-11/run.jsonl records 3900 seconds of
waits against 43200 seconds, followed by run_resumed with quota_wait_hours=0.
Validation: 592 unit tests passed.

## 2026-09-05 — Grok cancellation can mean attempted file output

The corrected Grok 4.6 seed-11 trial paused at tick 45 because agent-10 tried
to invoke the native write tool with its decision JSON as file content.
The CLI's permission layer cancelled the call, ending the turn with
PermissionCancelled rather than returning structured output. The user-turn
rulebook was present. This is not evidence of a provider outage or missing
rules, and the proposed file content was not salvaged as a valid decision.

The connector's exclusion list omitted the observed native tool name write.
It is now excluded for future launches, with command-construction regression
coverage. Existing studies remain pinned to their launch source; this change
has not been live-validated or applied to their harness. Their cancellation
and recovery history must remain visible in any eventual admission decision.

Evidence: native Grok session 01a06fd0-5d89-7cc0-b415-4b5a4f57c530,
events.jsonl and updates.jsonl; run-usage-partial-tick-45.jsonl in
runs/managed/grok-4-6-v7-corrected-20260905/seed-11.

## 2026-09-05 — Grok model switching overwrites the system-prompt override

Four controlled generic marker requests on installed Grok 1.0.5 reproduced
the difference: 4.5 omitted the system override in both plan and dontAsk
permission modes; 4.6 retained it in both modes. Historical inspection agreed:
20 of 20 original 4.5 sessions omitted the override, while 210 of 210 original
4.6 sessions retained it. The replacement coding prompt identified itself
as Grok 4.6.

Native model-setup logs showed 4.6 then 4.5 for 4.5 requests, and 4.6 then
4.6 for 4.6 requests. The public implementation applies the custom system
prompt at session creation, then overwrites the system message with the
agent template on a model change. An unchanged model skips that rewrite.
This explains the model-dependent delivery failure without different Agent
World rulebooks. Permission mode was ruled out in the controlled test.

Public source evidence, pinned to commit
72a61251fcffb464bcc687aeb5a998e5a98ec0c9 of xai-org/grok-build:
- [Session creation](https://github.com/xai-org/grok-build/blob/72a61251fcffb464bcc687aeb5a998e5a98ec0c9/crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs#L1094)
- [Model-unchanged condition](https://github.com/xai-org/grok-build/blob/72a61251fcffb464bcc687aeb5a998e5a98ec0c9/crates/codegen/xai-grok-shell/src/agent/handlers/model_switch.rs#L217)
- [System-message replacement](https://github.com/xai-org/grok-build/blob/72a61251fcffb464bcc687aeb5a998e5a98ec0c9/crates/codegen/xai-grok-shell/src/session/acp_session_impl/model_switch.rs#L86)

The public source snapshot is not asserted to match the installed binary
revision exactly; its mechanism agrees with the installed-binary traces.
The existing user-turn rulebook workaround avoids this system-message rewrite.
Native session identifiers and private diagnostic artifacts remain local.

## 2026-09-05 — More construction did not imply stronger survival in v7

Across seeds 11 and 41, Muse Spark 1.2 retained 17/20 agents with five completed
structures. Grok 4.5 built eight and Grok 4.6 built nine, but each retained
only 5/20 agents. Grok 4.5 also recorded 24 accepted trades. The ranking
therefore separates activity from sustained outcomes: construction and trade
counts alone would suggest a different ordering than survival-sensitive
competence. This is a two-seed observation, not a causal claim about building.

Evidence: the participant-v7 rows in data/model-benchmarks.sqlite,
model_results joined to models, and docs/v7-leaderboard-results-2026-09-05.md.
Only corrected-rulebook Grok studies are included; native cancellation and
checkpoint recovery caveats remain attached to those results.

## 2026-09-05 — The v6/v7 Grok comparison confounds reasoning with ledger work

The historical admitted Grok 4.6 v6 study used medium reasoning and averaged
3743 reasoning tokens per recorded decision; v7 low averaged 738. However,
the v7 launch also introduced a town-ledger action and a baseline instruction
to post useful missing facts, absent from the historical v6 source. Successful
notes cost one of four AP: Grok 4.6 posted 414 across 900 recorded decisions
(11.5% of the nominal action budget); Grok 4.5 posted 460 across 892 (12.9%).
This cost is observed; attributing the survival collapse to it requires an
ablation. Lower reasoning alone has not been isolated.

Both v7 Groks retained four agents in seed 11 and one in seed 41, with heavy
late-run losses. Their pooled competence gap is about six points, versus
within-model seed ranges of 25.9 and 32.0. Historical v6 Grok 4.5 evidence was
a Cursor diagnostic, unlike Grok 4.6's native-CLI study. The cross-version
ranking is not a controlled model-only comparison.

Zero pooled entrepreneurship is also not zero economic activity: v7 Grok 4.5
supplied 123 units of enterprise value but lost 90.75 units of living-accessible
value relative to starting endowments. Its seed-11 entrepreneurship was 19.96;
pooling the seed-41 losses makes the value-creation factor zero. Muse gained
200.75 units but had zero enterprise supply, zeroing the other factor.

Evidence: protocol-specific model_results/raw_metrics in the database;
corrected v7 Grok reports and ledger_note events; historical Grok 4.6 v6
source 8bbd62e; current interface.py baseline LEDGER RULE and
world.py _action_post_ledger_note. Native event audit found no tool executions
in the 992 retained historical v6 Grok 4.6 sessions; v7 Grok tool attempts were
cancelled, so successful hidden tool use is not supported as an explanation.
