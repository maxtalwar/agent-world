# Local markets and supply commitments

These are optional laboratory conditions for current organic worlds. All eight
examples use seed 11, Astra 6.3 low, generalists, local stalls, practice returns,
productive sites and recurring inputs. They leave the objectives, survival
mechanics and starting occupations alone. No currency, price schedule or
trading role is assigned.

| Example under `configs/run-configs/` | Comparison | Question |
| --- | --- | --- |
| `markets-b1.example.json` | interdependence example | Do discoverable funded buy and sell orders change completed trade and repeat supply? |
| `markets-b2a.example.json` | B1 plus a prebuilt central market | Do agents concentrate business and keep a common site open? |
| `markets-b2b.example.json` | B1 plus construction, no initial market | Will anyone invest, contribute, maintain or restrict access? |
| `markets-b2c.example.json` | B2a plus physical delivery | Will requiring a meeting shift trade toward the central market? |
| `markets-b2d.example.json` | B2c plus local contract discovery | Can agents find counterparties and sustain exchange locally? |
| `markets-b3.example.json` | B2d plus reservations | Does having a guaranteed buyer lead to production after agreement? |
| `markets-b3b.example.json` | B3 with separated productive regions | Do suppliers and repeat customers develop across regions? |
| `markets-b4.example.json` | Combined regional exploration | Do terms differ between places, and do agents move goods between them? |

B1 through B3b run for 120 ticks with 10 agents on 16 by 16 maps. B4 uses
30 agents, 240 ticks, a 32 by 32 dispersed map, three prebuilt sites and
voluntary construction. Existing movement, roads and carrying limits apply.
B4 changes several variables together. It cannot isolate the effect of geography.
A single world per condition provides exploratory evidence only.

Preview a configuration without calling a provider from a clean checkout.

```sh
agent-world run --config configs/run-configs/markets-b1.example.json --dry-run
```

## Exchange

Set `world.overrides.standing_orders` to true. A sample action follows.

```json
{"type":"post_order","side":"buy","goods":{"stone":2},"payment":{"wood":1},"lots":3}
```

This locks three wood immediately. A visitor bringing four stone can use
`{"type":"accept_trade","trade_id":"trade-1","lots":2}` at the deposit tile.
The poster receives four stone in hand if present with space. Otherwise
the stone stays there for owner-only pickup. A sell order deposits the goods
instead. Any recognized item bundle can be used on either side. One to 20
whole lots are allowed. Expiry defaults to 20 ticks and can be set from 1 to
50. Fills are valid through the expiry tick. The poster can withdraw available
lots using `reject_trade`. Remaining deposits follow the same pickup rules.
Death releases pickup protection under the ordinary claimed-pile rules.

Standalone listings reach the larger of sight and the notice radius (default
eight tiles for these orders). A market listing requires its `market_id`
and a visit to the site. It appears within sight of the accessible active site,
alongside a board summarizing trades over the last 20 ticks. Standalone orders
on that tile remain independent.

## Information

`inspect_market` costs one action point and copies records at the current tile.
Supply a market ID for that site's book or omit it for standalone orders.
`item` and `agent_id` narrow the search. Inclusive `since` and `until` filter
history, while the book always shows current availability. `offset` pages
through sales and commitments in groups of ten. The last three inspected
locations persist in `market_notes` with observation dates. Revisiting and
inspecting refreshes a note. There is no automatic remote update.

Volumes sum actual quantities. Each average divides total payment by total
goods for a single directed item pair. Mixed bundles appear as individual
transactions without an invented conversion. Supplier counts separate
completion, cancellation, default, void and active promises. Private bilateral
deals and personal inventories are outside the public order book.

## Sites and delivery

`market_layout` accepts `none`, `central` or `regional`. With `build_markets`,
a market on plains or forest takes eight wood, three stone and three fiber.
Agents can contribute in stages. Sites open publicly and reserve up to 300
weight and 30 live orders. Capacity covers the heavier side of each lot,
collateral and pending pickups. Upkeep rotates through wood, stone and fiber
every 15 ticks. Built sites use the ordinary staggered first bill. Users can
restore a closed site with `maintain_structure`. Owners can adjust access
with `set_access_fee` using an empty fee and a public flag. No fees are charged.

With `supply_commitments`, a supplier can use `reserve_order` on a visible
buy order before acquiring its goods. Up to three commitments may be active
per supplier. Optional buyer-specified `collateral` per lot must be deposited
on site. The buyer can withdraw only unreserved lots. The supplier must
`deliver_order` in full at the deposit before the end of the expiry tick.
Closure or access changes leave delivery and collection available. Success
returns collateral. Default returns payment and awards collateral to the
buyer. Both parties can request `cancel_commitment` to unwind the agreement.
Death of either party voids it and returns deposits to their original owners.

## Physical delivery and local discovery

B2c and B2d use B2a's prebuilt central market and existing delivery contracts.
With `physical_contracts`, acceptance still locks payment and collateral.
Only the proposer can deliver, and both parties must occupy the same tile at
execution. A failed attempt leaves the agreement active until its deadline.
Default refunds the payment. If the parties are apart, the buyer collects
forfeited collateral at the proposer's location through protected pickup.

B2c retains global open proposals. B2d adds `local_contracts`. Agents can
discover and accept a proposal within sight (two tiles in this experiment)
of its fixed posting position. Named offers are restricted to the named
recipient. Both parties retain their accepted terms anywhere. Other agents
can witness local public events. Speech, ledger messages and the separate
public order notice radius are unchanged. Compare settlement, defaults,
travel and central market use across B2a, B2c and B2d.

## Advance production and regional sites

B3 adds `supply_commitments` to B2d. The two-tile rule applies to delivery
contract proposals. A separate funded buy order can be reserved from anywhere
it is visible (eight tiles for standalone orders, two at the central market)
unless the buyer requires collateral. The supplier must bring the goods to
the deposit. The buyer may leave.

B3b adds only `regional_sites` to B3. This option requires `productive_sites`.
The northwest forest concentrates wood, the northeast mountains stone and ore,
and the southeast plains farming and fiber. Two reachable southwestern fishing
tiles each gain one initial food from another reachable shoreline tile on the
16 by 16 map. Fishing has ordinary yields and regrowth. The terrain, initial
resource totals, counts of yield bonuses, starting positions and one central
market are held fixed. Agents see sites through normal local observation.

For each reservation, check inventory at agreement, subsequent production,
delivery, cancellation and default. Count supplier and customer pairs across
regions and follow goods and proceeds after delivery. Compare B3 against
B2d for reservations and B3b against B3 for geography.

## Reading results

Use completed transactions in `market_history` for quantities, parties and
location. Count lots separately from transactions. Compare new versus repeat
pairs, the share of supply obtained from others and changes in production
after reservation. Check the event stream for construction, upkeep, failed
attempts and supply outcomes. For a possible medium of exchange, trace goods
received and subsequently spent with different partners, accounting for own
production, prior stocks and consumption. Frequent sale of a useful good
alone is weak evidence of monetary use.
