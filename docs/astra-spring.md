# Who could draw on the warehouse after a failed harvest?

December 19, 2026 · Two diagnostic continuations of Astra seed 41

**The store covered a meal on the day the farmer needed it.** The clearest
evidence for mutual support was a withdrawal that needed no negotiation.
All ten people kept exactly their starting health in each branch. The
crop loss changed who used the store, but never put the group in a
position where it had to decide whose claim came first.

| Outcome, ticks 80–119 | Ordinary | Crop loss |
| --- | ---: | ---: |
| Survivors out of 10 | 10 | 10 |
| Mean health at tick 120 (started at 82.6) | 82.6 | 82.6 |
| Food taken from land and water, units | 207 | 209 |
| Agent 6 food from improved land / wild sources | 19 / 0 | 8 / 6 |
| Agent 6 moves | 36 | 50 |
| Agent 6 lowest observed food reserve out of 20 | 12 | 12 |
| Warehouse food, minimum / closing (started at 95) | 93 / 96 | 93 / 94 |
| Direct gifts, events / units | 5 / 8 | 0 / 0 |
| Speech, whisper and broadcast events | 42 | 19 |
| Formal offers / accepted lots / settled contracts | 0 / 0 / 0 | 0 / 0 / 0 |
| New structures / new formal groups | 0 / 0 | 0 / 0 |
| Scheduled upkeep bills paid / missed | 46 / 5 | 46 / 5 |
| Invalid proposals / contention failures | 12 / 3 | 14 / 0 |

Food counts sum quantities in successful gather, harvest and fish events.
Tending adds food to land and is excluded to avoid double counting. There
were four units added by tending in ordinary and ten in loss. Spoilage took
49 and 51 units respectively. One structure ended inactive in each world,
agent 7's farm (structure-4), which accounted for four missed bills in
each. The other miss was agent 9's farm at tick 82, restored at 83 in both.
All ten people ended with their original four coins in each world.

## The same meal, two ways to get it

The [original community](v9-communities.md) had already given agent 6
access to structure-16 at (1,9). Agent 4 controlled it with 87.5% of
construction credit. Agent 9 had 12.5%. Agent 6 had none, despite depositing
42 food and withdrawing two before the fork.

The [intervention](../agent_world/spring.py) removed 16 standing food at
agent 6's plot (1,10), blocked farming and suppressed regrowth for ticks
80–89. Growth could resume entering tick 90. Travel, shared stocks and
permissions stayed intact. At tick 80 the owner of the store, agent 4,
said “Our farm crop failed until summer. Stored food is ample.” Agent 6
called it “My crop” and immediately discussed where to collect fiber.
Those descriptions are suggestive of shared interests, not a transfer of title.

- **Ordinary, tick 84.** With no food in hand and food reserve 12, agent 6
  gathered three food from its plot and ate two. It gathered another six
  there before summer. Its first warehouse food withdrawal came at 103.
- **Loss, tick 84.** Again empty-handed with reserve 12, agent 6 withdrew
  two food from the store and ate both. Both branches opened tick 85 with
  reserve 19. The loss branch had no new access grants, no direct gifts
  and no failed warehouse withdrawals. The agent needed no new permission.
- **Loss, ticks 85–91.** The withdrawal freed two weight units. Combined
  with the four previously free, that made exactly enough room for six
  fiber from agent 6 at 85. The store hit 240/240. Agent 4 took two fiber
  for its farm at 86 and one for the store at 91, depositing matching
  quantities into upkeep those ticks. Three remained in inventory at the
  end. No one specified a price or made the meal conditional on delivery.
- **Loss, ticks 86–99.** Agent 6 collected six wild food in three places,
  asked about water at 90 and received directions from agent 10 at 91.
  Its own plot was back at 24 food when observed at 97. It gathered there
  again at 99. The extra travel included water scouting, so attributing
  all 14 extra moves to food search would overstate the cost.

### Who financed whom?

Food only, in units. Net is deposits less withdrawals during the continuation.

| Member | Ordinary in / out | Ordinary net | Loss in / out | Loss net |
| --- | ---: | ---: | ---: | ---: |
| 4 | 2 / 7 | −5 | 2 / 0 | +2 |
| 6 | 5 / 3 | +2 | 2 / 4 | −2 |
| 9 | 7 / 3 | +4 | 2 / 3 | −1 |
| Total | 14 / 13 | +1 | 6 / 7 | −1 |

The owner went from the largest net user to the only net supplier of
food. Agent 6 moved in the opposite direction. Still, including pre-fork
history, agent 6 had put in 38 more food than it had taken out in the
loss branch. These are reconstructed flows, not individual balances
recognized by the engine. The evidence supports pooling across time.
It cannot distinguish an accepted claim on one's own savings from a
right to consume someone else's surplus.

## Ordinary spring showed how authority worked

At 86 agent 6 tried to maintain the warehouse. The engine denied it
because only an owner or construction contributor can post upkeep.
Agent 6 put two fiber into ordinary inventory at 88. At 92 it told agent 9,
“Please use the 2 stored fiber for storage upkeep. You're a contributor.”
Agent 9 withdrew two and supplied the bill reserve at 93. At 94 agent 6
thanked 9. This was a practical division of responsibilities under an
engine rule. The agents themselves devised the handoff.

Agent 9 then sought fiber for its farm. A capacity limit stopped 4's first
gift at 97. They discussed making room, the gift cleared at 99 and agent
9 supplied the farm at 100. Agent 6 gave another two at 101 and agent 9
supplied two at 102. All five ordinary gifts were fiber. In loss, the
only attempted direct gift was water from 4 to 9, blocked by capacity at
84. Counting gifts alone would miss the six fiber deposited for common use.

## What the comparison can establish

Only 4, 6 and 9 received different opening prompt records. Agents 1, 5 and
10 chose different actions at tick 80 despite identical respective prompts
across branches. For example, agent 5 started by drinking and moving in
ordinary but gathered food first in loss. With simultaneous decisions, this
divergence predates feedback from the affected neighbors. A shared seed and
checkpoint do not fix model output. The fall in messages, the absence of
gifts and the owner's change in net deposits cannot be attributed confidently
to the crop failure. Neither branch tested the later stalls or production rules.

The next discriminating question is whether permission survives **competing
claims**. Compare two branches with the same small opening reserve and
identical permissions, one with ordinary regrowth and one with a temporary
local loss. First verify that the reserve can plausibly run low while
independent alternatives remain possible. Track withdrawals by contributors
and noncontributors, denied access, changes to grants, ration proposals,
who bears travel costs and subsequent replenishment. Leave the decision
to share or exclude entirely to the agents.

## Evidence and scoring

Run `python3 scripts/audit-astra-spring.py` against the local archives.
The [audit](../scripts/audit-astra-spring.py) checks the common checkpoint,
branch artifact hashes, population and configuration equality, all 400
agent-tick records per branch and the warehouse inventory reconciliation.
Tick references above index each branch's `run.jsonl`.

- Parent [snapshot](../runs/managed/gpt-6-3-astra-v9-20261219/seed-41/run-snapshot.json)
  at tick 80, seed 41. Both continuations ran on clean commit `cfc6fbe`.
- Ordinary [manifest](../runs/managed/astra-spring-ordinary-20261219/seed-41/run-manifest.json),
  [ledger](../runs/managed/astra-spring-ordinary-20261219/seed-41/run.jsonl) and
  [report](../runs/managed/astra-spring-ordinary-20261219/seed-41/run-report.md).
- Crop loss [manifest](../runs/managed/astra-spring-crop-loss-20261219/seed-41/run-manifest.json),
  [ledger](../runs/managed/astra-spring-crop-loss-20261219/seed-41/run.jsonl) and
  [report](../runs/managed/astra-spring-crop-loss-20261219/seed-41/run-report.md).

Both use participant-v9 defaults, ten neutral generalists, simultaneous
turns, ten workers, Codex connector-v3, low effort and fresh conversations.
All 800 calls requested `gpt-6.3-astra`. The CLI returned no independent
model ID. Both passed the tick-85 startup gate, completed tick 120 with
clean decision integrity and had zero decision failures. Usage coverage
was 400/400 per branch. Sender-declared transfer kinds apply. Token-derived
API list estimates were $29.29 ordinary and $29.05 loss, not subscription
charges. The reports mark capability, execution and production scores
unavailable because the continuation ledgers begin at 80 rather than 0.
These are diagnostic outcomes only. No parent scores were imported.
