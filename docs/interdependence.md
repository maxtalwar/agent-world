# How could a division of labor pay for itself?

December 19, 2026 · Retrospective and proposed experiments

**Start with a settlement where people can save time by producing different things for each other.** Keep subsistence possible alone. Let agents decide who does what, whether payment is appropriate and what to accept. In v9 a productive neighbor sometimes became a benefactor, sometimes a trading partner, and occasionally both.

## Two communities worth studying

**One farm supported several households through different arrangements.** In
`claude-fable-5-2-v9-20261129/seed-73`, agent 10 performed 22 of the world's
30 harvest actions. At (8,8) it exchanged two food for two fiber for upkeep
at tick 11 and two food for two coins at tick 12. At ticks 41 and 54 it
gave two food each time to agent 6, followed by two preserved food at 58.
It gave agent 9 food at 62, 72 and 78. Its recorded intentions mention
hunger and help. The farmer reached three people. Counting sales alone
misses most of that activity. The gifts do not establish a debt.

**An upkeep bill brought three parties into a payment chain.** In
`gpt-6-2-sol-v9-20261128/seed-11`, agent 1 received one coin for two food
from 8 at tick 22 and another for farm access at 57. At 58 it granted
8 access to structure-2. At 66 and 71 agent 1 posted two-coin bids for
one fiber apiece. Agents 10 and 9 filled them at 68 and 72. Agent 1 had
zero fiber before each fill and put one fiber into structure-2 at 69 and
73. Agent 9 then bid one coin for two food at 74 and agent 1 filled it
at 75. All four spot exchanges settled at (8,8).

Agent 1's coin balance went from four to six and then to two after posting
both bids. It could have paid four out of its original endowment. Agent 9
also had four before selling fiber. These are examples of accepting and
later spending the same *kind* of asset. Neither requires the earnings to
finance the purchases. A crucial detail is that agent 1 created the bids
itself. A seller need never post a price in coins for coins to change hands.

## How typical was that?

The [v9 recipe](../agent_world/recipes/participant-v9.json) puts ten
generalists in an organic frontier economy for two 40-tick years. The
30 certified worlds cover ten model configurations and three maps apiece.
The counts describe these runs, with common seeds and different harnesses.
They are neither independent population estimates nor a model ranking.

| Observation | Count |
| --- | ---: |
| Survivors who extracted food, water and fiber themselves | 189 of 189 |
| Survivors who extracted at least four of food, water, fiber, wood and stone | 178 of 189 |
| Survivors who extracted all five | 116 of 189 |
| Survivors who logged the maximum gathering skill yield bonus before tick 20 | 180 of 189 |
| Gather actions among successful gather, mine, chop, fish and harvest actions | 9,578 of 12,056 |
| Worlds with a repeat supplier under the screen below | 11 of 30 |
| Spot listings offering coins / requesting coins, including mixed bundles | 105 / 5 out of 220 |
| Completed spot lots involving coins | 16 of 30 |
| Worlds with a direct coin transfer / later payment to a different person | 13 / 1 |
| Coin recipients observed again / seeing any later listing asking for coins / seeing one from a third party | 29 / 1 / 0 |

Astra's 30 survivors all extracted at least four staples and 24 extracted
all five. Twenty-nine had logged the maximum gathering bonus before tick
20. No direct coin payments occurred. Even capable builders can have
little reason to seek a regular supplier.

The [work rules](../agent_world/rules.py) and [engine](../agent_world/world.py)
explain why broad self-provision is cheap. Gathering water also trains
food and fiber. Starting at level one, six successful gathers unlock the
maximum +2 yield on the seventh. With room and supply, one AP can then
buy three units of any of the three from nature. Actual output is capped
by local stock and carrying space. A one-tile detour out and back on
plains costs two AP before any production or listing cost. A seller pays
one AP to post, a buyer zero to accept. Moving to a market exclusively
for one small purchase can cost more time than making the good. Shared
destinations and multiple lots can change that calculation.

### What the audit does and does not measure

Run `python3 -m agent_world.benchmark_db verify`, then
`python3 scripts/audit-v9-interdependence.py` with the local archives.
The script reuses the [community audit](../scripts/audit-v9-communities.py)
for catalog, admission, readiness and evidence checks. Each output row
points to a report. The adjacent `run.jsonl` contains the observations,
intentions and settled actions cited above. Provisional worlds are excluded.

- Breadth measures successful extraction at least once among final survivors.
  It cannot establish self-sufficiency or rule out concentrated work.
  Survival selection favors agents with time to diversify.
- A repeat supplier sent one raw staple in both years, reached at least
  two recipients overall and extracted at least the total sent. Fourteen
  agent–good combinations qualified. This permissive screen includes aid
  and two isolated transfers. It cannot trace individual units. Shared
  stock, access, construction, pile pickups and informal services sit outside it.
- Direct flows include accepted spot lots, settled deliveries and the gift
  action. Six coin transfers used the gift action, all labeled payment by
  the sender. A chain requires a later tick and three distinct parties
  within one world. Restricting to two-sided spot trades, coin, water and
  food each passed this weak test in one world apiece. Resale, clearing
  inventory and reciprocity remain possible. No established currency follows.
- Of 31 recipient–world pairs, 29 had later observations. Even pooling
  all public open listings recorded by anyone at each of those later
  ticks yielded zero third-party asks for coins for those recipients.
  This holds behavior fixed. Wider notices could change posting behavior.
  A recipient can still post a bid or negotiate privately. See also the
  [settlement replay](v9-communities.md#trade-replay).

## Proposed experiment sequence

The initial study was observational. The production experiment below is now available for opt-in use. The monetary comparisons remain proposals.

### 1. Make production worth dividing

Keep the neutral objective, identical initial skills, ordinary action names,
private inventories and unrestricted counterparties. No job assignments,
suggested prices, example trades, social goals or rewards for exchange.
Retain death, mistakes, refusal, gifts and shared ownership. Use one matched
seed 11 per condition, one model and harness, a common horizon of 120 ticks
and local stalls in every arm. First compare an unchanged production system
with the following two changes separately and together.

1. **Practice and equipment.** Separate water collection, edible gathering
   and fiber processing experience. Preserve basic water access and the
   initial food yield. Move the best productivity gains into repeated use
   of durable equipment, with diminishing returns and no occupation locks.
   Anyone can learn or switch. Hold aggregate potential output approximately
   constant in offline feasibility checks. Check effects on hunger separately.
2. **Complementary sites.** Keep the same total material stocks and regrowth.
   Put high-yield plots, coppices and quarries on different short routes
   around a shared water source. Keep ordinary alternatives accessible.
   Give long-lived farm, workshop and shelter assets recurring material
   needs on staggered schedules. Start by offsetting upkeep dates with
   unchanged total requirements. Rotate which agent starts near which
   advantage in a later replication. If this bundle matters, separate
   geography from timing before attributing the effect.

Before spending model calls, compare routes with actual AP, energy, inventory,
spoilage and upkeep constraints. A useful test case is three independent
producers each needing three units of a different input per cycle. If each
can make the missing input alone in three AP, a batch advantage yielding
three in one AP saves two AP each. A one-AP listing and a two-AP special
trip erase it. At a place already visited for water, one AP remains saved
per producer. This is illustrative arithmetic, not a forecast. Reject layouts
where mixing production never saves time or where solitude means certain
death. Leave the solution entirely out of the observations.

Record each agent's work time by activity, output, outside deliveries,
recipients' own production, health and unmet upkeep in each year. Look for
persistent differences among equally capable starters and recipients who
actually stop making something. Compare with a shuffle of producer labels
within year and neighborhood preserving each agent's total work and local
activity totals. Inspect concentrated output around one immovable resource
separately. Report shared stores, free provision and bilateral credit alongside sales.

### 2. Test whether an exchange medium is discovered

Proceed when multiple agents repeatedly need inputs from different partners.
Keep the production map fixed. Separate the value of an asset from the cue
in its name. Existing worlds hand everyone four weightless items called
`coin`. This tests adoption of a suggested token. It gives weak evidence
of independent invention.

- Compare the existing coin with an otherwise identical neutrally named
  durable counter. Rename consistently across inventories, recipes, tool
  descriptions and messages generated by the engine. No currency field,
  preferred payment slot, official conversion, redemption or mandatory fees.
- In a third world remove both issued tokens and minting. Allow ordinary
  goods, deferred reciprocation, shared provisioning or no exchange.
  This changes the asset set. Only the first two worlds isolate naming.
- Keep local records of actual settlements identical in format. In a later
  separate comparison vary the persistence of that factual history.
  Do not publish instructions, inferred prices or claims that others will accept.

Track every item symmetrically. Inspect a sale for X followed by spending X
with a different partner for a different good. Require repeated chains across
multiple holders and seasons, independent sellers quoting in X, and evidence
that someone accepted it for future purchasing power. Reconcile starting
stocks, production, consumption, escrow, returns, pickups and other inflows
before claiming that earnings enabled spending. Distinguish a unit of account
from what actually settles transactions. A shared store with negotiated access
or a network of reciprocal debts is a substantive alternative outcome. If
these dominate, investigate who sets terms and who gets excluded before
adding any more incentives to use tokens.

## Implemented production experiment

[Example managed configuration](../configs/run-configs/interdependence.example.json)
uses the v9 recipe as an ordinary experiment with ten equal generalists,
neutral objectives, seed 11 and 120 ticks. Local stalls are enabled and
notice reach stays at normal sight. Starting coins, minting, prices chosen
by agents, decline rights, survival, death and local access rules are unchanged.
The new rulebook entries describe work, local terrain and maintenance only.
No model-backed run was started by this implementation.

For a matched control keep `local_stalls` on and remove the other three
overrides. Enable each separately to isolate its effect, then combine them.
Give each condition a unique run ID. All three require the current organic
economy. Existing published recipes leave them off.

| Override | Change |
| --- | --- |
| `practice_returns` | Gathering food, water and fiber trains separate skills. At default intervals, non-water yield bonuses arrive after 3 and 9 skill gains, and energy discounts after 4 and 12. Water retains its old learning rate. At +2 skill yield an equipped tool adds one further unit before limits. Tools and advanced tools last 12 and 24 successful work uses. At crafting level 4 an accessible working workshop saves one AP per craft, minimum cost one. |
| `productive_sites` | The 16×16 map gets two sites each for tending, fiber, timber and mining near central water. The 32×32 map gets eight of each. Local observations show site bonuses. Rich extraction adds one within stock and load limits. Tending adds three before seasonal and hidden modifiers. Nearby productive sites draw initial stocks from more distant tiles of like terrain, leaving at least one at each positive donor. Initial world totals and wild regrowth rules stay fixed. |
| `recurring_inputs` | First bill is due one full interval after completion plus 0–3 ticks by location. Existing intervals and one-unit quantities remain. Each paid bill advances the cycle. Farm plots use fiber, wood, fiber, stone. Workshops use wood, stone, wood, ore. Other maintained buildings alternate two materials. Owners and contributors can prepay. Unpaid sites stay inactive and owe the same item until supplied. |

The cycle changes **which** materials are required, so constant unit counts
do not imply constant hauling cost. A stone weighs three times as much as
a fiber. Wild stock conservation also does not guarantee equal realized
production. The new farm, workshop and equipment returns can change output.
These are deliberate experimental differences. There are no new occupations,
currencies or assigned providers.

### Feasibility checks

[Engine tests](../tests/test_interdependence.py) cover these examples.

- Two workers start at (7,8) and (7,9), one with woodcraft 4. Both need
  at least two wood and one stone at (8,8). Collecting separately along
  the tested routes costs 16 AP in total. Dividing the work costs eight
  including movement, posting and acceptance. Both use existing rich sites
  and carry limits. Separate collection leaves extra stock. This compares
  marginal AP to meet a target, excluding prior training, capital costs,
  waiting and bargaining. It is not a prediction of market volume.
- A single agent starting at (6,10) can build and maintain a farm and
  shelter and survive all 120 ticks without transfers. This is a scripted
  path with map knowledge. The repository's simple forager died in both
  the baseline and treatment in a separate seed-11 solo check. The route
  establishes possibility only, with no competing population.
