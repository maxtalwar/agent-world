# When everyone needed stone

December 21, 2026 · Astra interdependence experiment · Seed 11

**Maintenance created recurring demand, but no one became a regular supplier
to the market.** All three completed trades exchanged two food for one
construction material. No coins changed hands in a settled transaction.
The most durable arrangements involved managing assets together.

All ten agents survived. Diagnostic scores were 93.5 capability, 97.7
execution (4,402 valid actions of 4,505) and 206.6 production (2,479 units
of accounting value added over 1,200 agent-ticks, expressed per 100).
Mean final-window health was 90.5. These results are outside the leaderboard.

## The three years

| Ticks | New buildings | Maintenance actions | Missed bills | Spot listings | Delivery proposals | Deals | Gifts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0–39 | 13 | 21 | 4 | 7 | 0 | 2 | 8 |
| 40–79 | 4 | 47 | 12 | 10 | 8 | 0 | 4 |
| 80–119 | 0 | 53 | 8 | 6 | 3 | 1 | 1 |

Agents built eight farm plots, seven shelters, one irrigation system and
one store. Five builds had multiple contributors. Maintenance actions
deposit stock, sometimes ahead of time. Scheduled bills are separate events.
Of 120 bills, 96 were paid. By material, they missed 12 of 23 stone bills,
11 of 46 wood bills and only one of 51 fiber bills. Repeated misses can
represent the same outstanding obligation. Only one farm was inactive at
the end. No formal groups formed.

### Three deals, three uses

| Tick | Exchange | Evidence of use |
| --- | --- | --- |
| 32 | Agent 1 gave agent 3 two food for one stone | 1 started at full load. The stall held the stone as item-6. At 33, 1 picked it up and supplied irrigation upkeep. |
| 39 | Agent 7 gave agent 10 one wood for two food | 10 carried it home and reactivated its farm at 41. |
| 106 | Agent 7 gave agent 6 one wood for two food | 6 announced receipt and supplied irrigation at 107. |

The first deal demonstrates deferred payment collection with a full pack.
All three submitted spot acceptances succeeded. Only 3 of 23 listings
settled, the other 20 expired. Of 23 listings seen by a potential buyer,
17 appeared to someone carrying the payment and just four appeared to
someone already on site with the payment and enough space. Those are
start-of-turn observations. Agent 10 moved to buy during tick 39, so the
four are not an upper bound. The report's combined total of 34 includes
11 delivery proposals. Seven expired, three were canceled, one was still
proposed. The report's separate credit contract count does not count these.

### What happened to the money?

Six spot offers and nine delivery proposals offered coins, sometimes
bundled with goods. None settled. Four coins for one stone appeared in
seven delivery proposals. That was a recurring bid, never an executed
price. Nine agents finished with four coins apiece. The other four coins
were in a pile owned by agent 2 at (7,5).

- **Food beat a coin bid, with different pickup terms.** At 37–38 agent 10
  offered three coins for wood at (8,8). Agent 7 offered the wood for two
  food at (6,8) and said (8,8) was full. Agent 10 walked there. This does
  not isolate a preference for food from the cost of delivery.
- **A gift preempted a purchase.** Agent 3 gave 1 a wood for shared shelter
  upkeep at 51. At 52 it could have accepted 1's two-coin listing for wood.
  Instead it reminded 1 of the gift and planned to take the remaining wood
  to its own shelter. At 53 it offered coins for stone in a broadcast.
- **A real attempt to earn coins lost a race.** At 89 agent 4 proposed
  four coins for a stone. At 90 agent 9 announced it was bringing the
  stone home. Agent 5 saw contract-9 open at 91, mined two stone and tried
  to accept. In the same simultaneous turn, 4's cancellation resolved
  first. The engine logged an invalid proposal. Agent 9 reactivated the
  farm that tick. An acceptance would still have required settlement.
  Zero completed coin payments understates willingness to accept coins.

### Specialization or common provision?

Every agent extracted food, water, fiber, wood and stone at some point.
Every agent extracted at least four of the five in each 40-tick year.
Eight still extracted all five in the final year. Agent 8 crafted all
four tools and broke all four through use. Agent 7 supplied wood twice
at the same price to different people, 67 ticks apart. These are signs
of differentiated activity with little evidence of durable dependence
on a specialist. Two food appearing in each transaction does not establish
that anyone accepted food in order to spend it elsewhere.

Agents 1 and 6 jointly built a farm, irrigation and shelter at ticks 11,
16 and 22. They both kept supplying irrigation through the run. Agents
4 and 9 built a shelter at 16, then negotiated storage access at 58–60.
Agent 9 provided fiber at 63 and agent 4 agreed to handle upkeep. Their
net deposits were 58 food and 45 water from 4, 25 food and 23 water from
9. The store ended at 219/240 weight. Both contributed substantially.
Stockpiling by itself does not show redistribution. Direct gifts across
the world totaled nine food, eight water, three wood and one fiber.

## Interpretation and follow-up

This was one 120-tick diagnostic world with local stalls, separate
practice, productive sites and recurring inputs enabled together. No
matched control isolates their effects. The population began as equal
generalists with neutral objectives. No conclusions about v9 improvement
or typical Astra behavior follow from this one world.

The next useful comparison would hold those settings fixed and test
whether someone can profitably fill several small orders on one trip.
For instance, compare the same map with and without a shared, persistent
list of public requests, retaining actual travel, escrow, deadlines and
the right to cancel. Track deliveries per journey, repeat suppliers,
customer mining trips avoided, unused stock and third-party spending of
earnings. If nobody has surplus stone after their own bills, improving
visibility alone has little reason to help.

## Evidence

Run `python3 scripts/audit-astra-interdependence.py` with the archived
[manifest](../runs/managed/astra-interdependence-20261219/seed-11/run-manifest.json),
[ledger](../runs/managed/astra-interdependence-20261219/seed-11/run.jsonl),
[report](../runs/managed/astra-interdependence-20261219/seed-11/run-report.md)
and adjacent snapshot, checkpoint receipt and usage file. Tick references
are ledger ticks. The [audit](../scripts/audit-astra-interdependence.py)
checks artifact hashes and one observation, response and usage row per
agent-tick. The managed controller completed on clean source da4838c.
Startup passed and decision integrity was clean with zero model failures.
Transfer kinds were sender-declared. All 1,200 calls requested gpt-6.3-astra
through Codex, low effort, connector-v3, fresh conversations, ten workers.
The CLI did not independently identify the response model. The token-derived
list estimate was $74.09. Calls used the ChatGPT plan.
