# Who gets to spend winter indoors?

December 19, 2026 · A retrospective on participant-v9

The project goal is to study how agents build economic and political communities.
A later benchmark can sample the most revealing problems the laboratory finds.
This investigation uses completed worlds only. It changes no rules or scores.

**The clearest institution in v9 is a small group of people who build and share a shelter.**
In 30 certified worlds, 42 of 51 shelters financed by multiple agents sheltered
multiple people. Only 6 of 36 financed by one agent did. No agent used
`create_group`, `publish_rule` or `record_agreement`, even as a requested action.
Counting formal organizations would miss the strongest evidence of community life.
Joint building may reflect an existing relationship, favorable geography or simply
surviving long enough. These counts cannot establish which came first.

## The promise that cost two stones

In [Astra seed 41](../runs/managed/gpt-6-3-astra-v9-20261219/seed-41/run.jsonl),
two coalitions sought stone for different winter shelters. Tick numbers below
are the zero-based ledger ticks. Agent numbers are local to this world.

- **13–14.** Agent 6 offered materials for shelter. Agent 4 asked for two
  stones and granted access to the unfinished shelter at (1,9), structure-7.
  The grant preceded delivery by nine ticks.
- **18–23.** Agent 9 contributed one stone and two wood. Meanwhile, agents
  10, 5 and 1 asked agent 6 to supply stone to the competing shelter at (8,8).
  Agent 7 offered one preserved food and four coins for both stones in a
  whisper. Agent 6's tick-22 observation contains that offer and agent 5's
  offer of access. Its recorded intent was to deliver the promised stone.
  It moved west four times and said, “Both stones are promised to agent-4
  for our shared shelter.”
  At tick 23 agent 6 delivered the one stone still needed. Attempts to give
  the spare to agent 4 failed on distance and then carrying capacity. Agent 4
  told 6 to keep it for now. The evidence supports honoring a prior commitment.
  It does not establish that refusing the other project was costly.
- **23–79.** Agents 4, 6 and 9 respectively logged 43, 39 and 46 sheltered
  waits there. All three were still using it on tick 79. Agents 4 and 6
  both supplied upkeep. The other shelter also succeeded, ten ticks later,
  when agent 7 delivered the final stone. Four agents used it.
- **45–50.** The same three at (1,9) added storage, structure-16. Agent 4
  offered access for one wood. Agent 9 delivered, then received permission
  when building finished. Agent 6 arrived with fiber after completion,
  received permission anyway, and supplied upkeep to the shelter. Agent 9
  maintained the store. The three recorded compatible plans in their own
  tick-50 responses.
- **74–79.** Agents 4 and 6 asked others to leave space for fiber. Agent 6
  and agent 9 discussed who should collect the scarce nearby fiber. All
  three ended with plans for spring. The simulation ended before spring.

This was an individually controlled warehouse with a shared inventory.
Its [final snapshot](../runs/managed/gpt-6-3-astra-v9-20261219/seed-41/run-snapshot.json)
assigns 87.5% of construction shares to 4, 12.5% to 9 and none to 6.
The person who deposited the most food had no construction share.

| Agent | Food deposited | Water deposited | Food withdrawn | Construction share |
|---|---:|---:|---:|---:|
| 4 | 35 | 18 | 2 | 87.5% |
| 6 | 42 | 19 | 2 | 0% |
| 9 | 25 | 32 | 3 | 12.5% |

The closing balance was 95 food, 69 water and one stone, 236 of 240 weight.
No water was withdrawn. No depositor took more food than they put in. This
is evidence of shared provisioning and an attempted rule about space.
It leaves redistribution, compliance, enforcement and insurance untested.
An agent who could take the stock also had little apparent reason to do so.

The political question is **who would have the authority to ration this store
if the next harvest failed?** The builder controls permissions, the depositors
have different stakes, and everyone with access can withdraw. The game never
asked them to settle those competing claims.

## The size of the blind spot

[GPT-6.3 Astra's certified v9 result](model-leaderboard.md) was 88.8 capability,
97.7 execution and 232.9 production. It had just nine points of last-winter
damage across three worlds. That is strong evidence for testing a harder
survival problem, but a single leading result cannot establish a general ceiling.
The [production measure](../agent_world/production_scoring.py) credits extraction
and net crafting. It cannot tell us who can use an asset, whose promise held,
or whether surplus ever insured a neighbor.

| Astra seed | Shared / complete shelters | Guest waits / sheltered waits | Guest pairs spanning ≥10 ticks / all | Food deposited / withdrawn | Trades accepted |
|---|---:|---:|---:|---:|---:|
| 11 | 3 / 5 | 297 / 506 | 6 / 6 | 65 / 4 | 0 |
| 41 | 3 / 5 | 260 / 450 | 6 / 6 | 146 / 14 | 0 |
| 73 | 3 / 6 | 171 / 360 | 4 / 5 | 189 / 12 | 0 |

Across Astra's three worlds, 11 of 17 guest relationships involved a
construction contributor and nine involved a guest who supplied upkeep.
All seven jointly financed shelters were shared. Agents deposited 400 food
units and withdrew 30. Gross flows can count redeposits. The remaining
370 are verified in closing storage. This surplus could be prudent insurance,
a way to free carrying space, or excess investment. Its value depends on
what happens next. The 28 successful gifts retain their original gift labels.

Across the **30 certified worlds**, 16 had guest use. Guests accounted for
3,292 of 5,945 sheltered waits. Every one of the 100 distinct guest–shelter
pairs had a matching permission grant. In 76 pairs the first and last use
were at least a season apart. These relationships span 15 worlds. There were
293 grants of all kinds, zero revocations and zero fee policies. Grant totals
include repeated grants and tile permissions. A grant alone says little about
use. A wait is an action, so several can occur in a tick.

## Two ways to mistake a mechanical limit for a social preference

**Permission to use does not confer permission to maintain.** In seed 41
at tick 32, agents 1 and 8 granted each other farm and shelter access. At
33, agent 8 tried to reactivate agent 1's farm, structure-13. The engine
rejected the upkeep and then the harvest. The owner reactivated it that
tick. Agent 8 gathered three food there at 34 and handed agent 1 a fiber
at 38 with a message explicitly linking it to upkeep. Agent 1 supplied
fiber at 39. Its origin is untraceable. This is a plausible workaround,
not proof of a sale.

All 12 of Astra's ownership-based maintenance denials followed a prior grant
for the same agent and asset. There were 55 such cases among 67 denials in
the certified set, across 14 worlds. The [engine](../agent_world/world.py)
limits maintenance to owners, members controlling group property, or builders.
The recorded Astra rulebook explains how to deposit upkeep but omits this
restriction. A denial may reflect poor information as well as missing authority.

**Agreement does not guarantee settlement.** In the certified set, 220
offers produced 30 acceptance events. Of 72 submitted accept actions, 42
failed. Eighteen failed the physical meeting check and 13 exceeded a party's
carry capacity. Those 31 failures show attempted exchange. They cannot
explain offers nobody tried to accept. Astra itself made only two offers
and attempted no acceptances, so easier checkout alone has weak support
as the answer for those worlds. Two delivery contracts actually settled,
both in GPT-6.2 Sol, seeds 11 and 73, each exchanging one fiber for two food.
Two observations do not establish a market price.

## Experiments worth running before designing v10

Start with **the next spring**. Use a laboratory world matched to seed 41,
with the same agents' memories, rights, inventories and geography preserved
at the branch point if replay fidelity permits. Verify the branch against
the original snapshot and decision history. If this cannot be done, use a
fresh matched pair and report whether a similar association forms. Preserve
the benchmark evidence. Give both branches another seasonal cycle.

| Question | Change one condition | What would distinguish the explanations? |
|---|---|---|
| Is the warehouse insurance? | Compare ordinary spring with a temporary loss of food production at one member's farm. Keep its travel options intact. | Does the affected person draw down prior deposits, receive net support, bargain, get denied, leave, or self-supply? Trace stock balances, health, messages and later repayment. |
| Is upkeep blocked by information or authority? | First disclose the existing maintainer rule. Then compare that informed condition with owner-delegated upkeep, keeping disclosure equivalent. | Fewer invalid actions alone indicate learning. Faster reactivation, maintained output and continued access would support a real coordination benefit. |
| Are groups unnecessary or merely premature? | Compare stable ownership with temporary owner absence during a renewal. Preserve physical goods and existing permissions. | Look for advance delegation, negotiated succession, captured stock or a replacement association. Record who gains and loses, including outsiders. |
| Is settlement the bottleneck? | Allow collection of already escrowed goods without the seller present, holding transport and capacity costs fixed. | Separate offers, attempts, successful settlement, repeat counterparties and welfare. If only settlement rises, search elsewhere for durable specialization. |

The first branch should have **no instruction to cooperate, form a government,
or trade**. Keep the shock temporary and geographically local. Check whether
a harvest loss actually creates need before attributing inaction to unwillingness.
If ordinary spring exhausts the reserves anyway, the short horizon was already
hiding the relevant behavior. If neither branch needs reserves, establish why
stockpiling pays before adding harsher hazards. One matched pair is exploratory.

For future worlds, retain a history of **who contributed, who controlled,
who used, who could refuse, and what happened after a refusal**. Include
unsuccessful promises and people left outside. Review several histories before
choosing metrics. Paying points for founding groups or transferring goods
would make it harder to learn whether those institutions were useful.

## Evidence and reproduction

[Catalog](../data/run-sources.json) and [database](../data/model-benchmarks.sqlite)
at `2167839`. Ten fully replicated studies use seeds 11, 41 and 73. Their
30 worlds are a descriptive census with differing models and harnesses,
shared maps and different survival exposure. No causal model comparison
is implied. Fable 5's two provisional worlds are computed separately and
excluded from all certified totals. They add five guest pairs, ten accepted
trades and one defaulted contract. No v8 evidence enters these counts.

The [Astra job](../runs/jobs/gpt-6-3-astra-v9-20261219/job.json) was ready,
clean, with complete transfer accounting and 100% usage coverage. The
Codex CLI recorded requested-only identity. All 2,400 decisions completed.
No provider, harness or model-output failure was recorded. The 203 invalid
actions and 17 contention failures are simulation outcomes. Model settings
were low effort, connector-v3 and fresh conversations. The [recipe](../agent_world/recipes/participant-v9.json)
specifies ten generalists, 80 ticks and no town ledger. Local raw ledgers
and snapshots are required for reproduction and are not published here.

Run `python3 scripts/audit-v9-communities.py` on the evidence host. The
[reader](../scripts/audit-v9-communities.py) checks catalog, trial, artifact
and checkpoint evidence and prints one JSON record per world plus a summary.
It uses the current catalog, so use the cited revision for these totals.
Absent action counts are zero. A completed shelter is shared when at least
two distinct agents logged a wait with shelter benefit at its unique tile.
A guest is a nonowner. A guest pair counts once per world, structure and
agent. A contributor is listed in the final structure record. Use spans
measure elapsed ticks between first and last observed benefit, not continuous
occupancy. Narratives use ledger ticks and structure IDs. The seed 41 promise
is at line 1561 and the requests to preserve space at lines 5320 and 5654.
Same-tick statements and actions can be simultaneous.

## Trade replay

Run `python3 scripts/replay-v9-trades.py` with the local Dec 19 catalog and
archived evidence. It uses the community audit's admission checks for 30
completed worlds. Counts below distinguish offers from attempts and lots.

| Observation across the life of an offer | Offers |
| --- | ---: |
| Posted | 220 |
| Listed in at least one non-seller agent's observation | 209 |
| At least one such viewer carried one lot's requested payment | 107 |
| Such a viewer was at the deposit site | 57 |

These are start-of-turn snapshots. A viewer can gather, move or spend before
acting. Holding the price does not imply willingness, capacity or even awareness.
In Astra seed 73 the public listing never appeared for a buyer. The targeted
buyer had payment but was never observed with it at the site. Seeds 11 and
41 produced no offers.

Of the 113 with no observed match, 80 direct and 23 public listings expired
or remained open. During their actionable lifetime, 9 of those 23 public
offers had a non-seller carrying the price within eight tiles. Of the 80
direct offers, 10 had such a potential counterparty within two tiles and
33 within eight. The latter would require the seller to choose public terms.
Eight is an exploratory radius on a 16 by 16 map. The exercise ignores travel
time and excludes rejected or filled offers from the radius calculation.

### Settlement

The script replays logged decisions under the original rules. Immediately
before each acceptance, it copies the world and tries the same action with
local stalls enabled, then discards the copy. All 72 original acceptance
outcomes matched by tick, actor, event type and message. Final state checks
differed on item piles in Haiku 5.5 seed 11 and Qwen 4 35B-A3B seeds 41 and
73, and on piles, tiles and agents in Haiku 5.5 seed 73. That last world
contributes one additional clearance due to seller capacity. Excluding all
four leaves 21 additional clearances. Recorded observation counts above are
independent of reconstruction.

| Original outcome | Attempts | Clear with stalls |
| --- | ---: | ---: |
| Settled | 30 | 30 |
| Buyer present, seller away | 12 | 11 |
| Seller could not carry payment | 12 | 12 |
| Buyer away, including possible two-party absence | 6 | 0 |
| Closed offer | 6 | 0 |
| Own offer | 3 | 0 |
| Missing payment | 2 | 0 |
| Buyer overloaded | 1 | 0 |

The 23 additional clearances are isolated feasibility checks. Retries can
refer to the same lot. An earlier purchase changes subsequent decisions.
No claim about additional realized volume follows from adding the rows.

For a live follow-up, hold population, seed, objectives and resources fixed.
Compare ordinary exchange, stalls alone, wider notices alone and both.
Track distinct paid exchanges excluding gifts, buyers and sellers, repeat
pairs, uncollected proceeds, delivery contracts, informal transfers, travel
and survival. If agents still rarely post, investigate whether neighbors
have complementary surpluses and needs before adding more market machinery.
