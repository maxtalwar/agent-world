"""Optional funded orders, local market records and advance supply agreements."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from dataclasses import asdict

from agent_world.models import Position, Structure, SupplyCommitment, TradeOffer
from agent_world.rules import RESOURCE_WEIGHTS, Recipe

MARKET_RECIPE = Recipe({"wood": 8, "stone": 3, "fiber": 3}, {}, 3, 10, ("plains", "forest"))
UPKEEP = ("wood", "stone", "fiber")
CAPACITY = 300
ORDER_LIMIT = 30
SUPPLIER_LIMIT = 3

# Only these opt-in actions extend the schema. Normal bilateral trade still works.
PARAMETERS = {
    "post_order": {"side": "buy|sell", "goods": "counts/lot", "payment": "counts/lot",
                   "lots": "1-20 optional", "expires_in": "1-50 optional", "market_id": "optional"},
    "inspect_market": {"market_id": "optional", "item": "optional", "agent_id": "optional",
                       "since": "tick optional", "until": "tick optional", "offset": "optional"},
    "reserve_order": {"trade_id": "buy order", "lots": "optional"},
    "deliver_order": {"commitment_id": "string"},
    "cancel_commitment": {"commitment_id": "string"},
}


def actions(commitments):
    for name, params in PARAMETERS.items():
        if not commitments and name not in ("post_order", "inspect_market"):
            continue
        if commitments and name == "post_order":
            params = {**params, "collateral": "supplier counts/lot optional"}
        yield {"type": name, "parameters": params, "cost": {"action_points": 1, "energy": 0}}


def with_lots(action):
    if action["type"].strip() == "accept_trade":
        return {**action, "parameters": {**action["parameters"], "lots": "optional for post_order"}}
    return action


def instructions(world):
    lines = [
        "",
        "PUBLIC ORDERS:",
        "- post_order here lists goods and payment per lot for 20 ticks by default. Buy deposits payment, sell deposits goods. All lots funded now.",
        f"- Standalone orders reach radius {world['order_radius']}. accept_trade at the deposit tile fills one or more available lots. Bring receive to take give.",
        "- reject_trade cancels your unreserved remainder. Collect remote refunds or proceeds in payments_to_collect via pick_up at their location.",
        "- inspect_market copies records at this tile into market_notes. Last three inspections by location persist as dated observations.",
        "- Filter history by item, agent_id or inclusive ticks since/until. offset pages 10 newest sales and commitments. Averages cover single-item pairs only.",
    ]
    if world["build_markets"] or world["market_layout"] != "none":
        lines.extend([
            "- Use market_id when posting or inspecting at a market. Within sight, market_boards shows recent volume and average terms alongside market listings. Omit ID for standalone orders.",
            "- Markets open publicly, up to 30 orders and 300 weight reserved for exchange and collateral. Users may maintain them with wood, stone, fiber in rotation every 15 ticks.",
            "- Owners can change public access via set_access_fee with empty fee. Closure blocks new business, not pickup or committed delivery.",
        ])
    if world["supply_commitments"]:
        lines.extend([
            "- reserve_order can lock visible buy lots before you have the goods. Payment stays funded through expiry. Up to 3 active commitments.",
            "- Orders without collateral can be reserved within notice range. Required collateral must be deposited on site per lot.",
            "- deliver_order brings all promised goods to the order tile for payment and collateral. Missed deadlines return payment and award collateral to the buyer.",
            "- cancel_commitment requires both parties to issue it. Mutual cancellation returns deposits. Active terms are in active_commitments.",
        ])
    return lines


def seed_markets(state):
    layout = state.config.market_layout
    if layout == "none":
        return
    # Place on existing passable land, even when the center is open water.
    targets = [(0.5, 0.5)] if layout == "central" else [(0.25, 0.25), (0.75, 0.25), (0.5, 0.8)]
    for i, (x, y) in enumerate(targets, 1):
        target = Position(round(x * state.config.width), round(y * state.config.height))
        land = (Position(col, row) for row, tiles in enumerate(state.tiles) for col, tile in enumerate(tiles)
                if tile.terrain == "plains" and not tile.structure_ids)
        pos = min(land, key=target.distance_to)
        key = f"market-{i}"
        state.structures[key] = Structure(key, "market", pos, "town", public_access=True,
                                          capacity=CAPACITY, upkeep=Counter(wood=1),
                                          upkeep_interval=15, upkeep_cycle=UPKEEP)
        state.tile_at(pos).structure_ids.append(key)


def weight(items):
    return sum(RESOURCE_WEIGHTS[item] * n for item, n in items.items())


def scale(items, lots):
    return Counter({item: n * lots for item, n in items.items()})


def load(state, site):
    # Hold enough space for either side after exchange and any required security.
    orders = [t for t in state.trades.values() if t.market_id == site.id and (t.lots_remaining or t.reserved)]
    used = sum((max(weight(t.give), weight(t.receive)) + weight(t.security))
               * (t.lots_remaining + t.reserved) for t in orders)
    for pile in state.item_piles.values():
        if pile.payment_for in state.trades and state.trades[pile.payment_for].market_id == site.id:
            used += RESOURCE_WEIGHTS[pile.item] * pile.quantity
    return {"reserved_weight": used, "orders_in_use": len(orders), "order_limit": ORDER_LIMIT}


def order_record(trade):
    return {"trade_id": trade.id, "market_id": trade.market_id, "side": trade.side,
            "poster": trade.from_agent, "position": asdict(trade.escrow_position),
            "goods": dict(trade.receive if trade.side == "buy" else trade.give),
            "payment": dict(trade.give if trade.side == "buy" else trade.receive),
            "collateral_per_lot": dict(trade.security)}


def commitment_record(state, commitment):
    return order_record(state.trades[commitment.trade_id]) | asdict(commitment)


def observations(state, agent, visible_sites):
    """Only local public commitments and the observer's own obligations travel with them."""
    records = []
    for c in state.commitments.values():
        trade = state.trades[c.trade_id]
        if c.status == "active" and (agent.id in (trade.from_agent, c.supplier)
                or (trade.market_id in visible_sites if trade.market_id else
                    agent.position.distance_to(trade.escrow_position) <= state.config.visible_radius)):
            records.append(commitment_record(state, c))
    boards = []
    for site in visible_sites.values():
        rows = archive(state, site.id, site.position, {"since": max(0, state.tick - 19)})
        boards.append({k: rows[k] for k in ("market_id", "position", "since", "sales_count", "volume")})
    return {"active_commitments": records, "market_boards": boards,
            "market_notes": deepcopy(list(state.market_notes.get(agent.id, {}).values()))}


def archive(state, site_id, position, query):
    """Copy public records at inspection time. Later remote changes never refresh a note."""
    since = query.get("since", 0)
    until = min(query.get("until", state.tick), state.tick)
    item, who = query.get("item"), query.get("agent_id")
    offset = query.get("offset", 0)

    def matches(t):
        return (t.side and t.market_id == site_id and t.escrow_position == position
                and (not item or item in t.give or item in t.receive))

    orders = [order_record(t) | {"available": t.lots_remaining, "expires": t.expires_tick}
              for t in state.trades.values() if matches(t) and t.status == "open"
              and (not who or who == t.from_agent)]
    sales = []
    prices = Counter()
    for row in state.market_history:
        if "side" not in row or not since <= row["tick"] <= until:
            continue
        trade = state.trades[row["trade_id"]]
        if not matches(trade) or (who and who not in (row["seller_id"], row["buyer_id"])):
            continue
        sales.append({k: row[k] for k in ("tick", "seller_id", "buyer_id", "give", "receive", "trade_id")})
        if len(row["give"]) == len(row["receive"]) == 1:
            (good, qty), = row["give"].items()
            (pay, amount), = row["receive"].items()
            prices[good, pay, "units"] += qty
            prices[good, pay, "paid"] += amount
    contracts = [commitment_record(state, c) for c in state.commitments.values()
                 if matches(state.trades[c.trade_id]) and since <= (c.resolved_tick or c.created_tick) <= until
                 and (not who or who in (c.supplier, state.trades[c.trade_id].from_agent))]
    reliability = {}
    for row in contracts:
        reliability.setdefault(row["supplier"], Counter())[row["status"]] += 1
    return {"as_of": state.tick, "market_id": site_id, "position": asdict(position),
            "since": since, "until": until, "item": item, "agent_id": who, "offset": offset,
            "open_orders": orders, "sales_count": len(sales), "sales": sales[::-1][offset:offset + 10],
            "volume": [{"goods": g, "payment": p, "units": n,
                        "average_payment_per_unit": round(prices[g, p, "paid"] / n, 4)}
                       for (g, p, field), n in prices.items() if field == "units"],
            "supplier_records": reliability, "commitment_count": len(contracts),
            "commitments": contracts[::-1][offset:offset + 10]}


def valid_bundle(items):
    return (isinstance(items, dict) and bool(items)
            and all(k in RESOURCE_WEIGHTS and type(n) is int and n > 0 for k, n in items.items()))


class Market:
    """One action or end-of-tick settlement against the engine's transactional state."""

    def __init__(self, engine):
        self.engine = engine
        self.state = engine.state

    def act(self, agent, action, ap):
        kind = action["type"].strip()
        if kind in ("post_order", "inspect_market"):
            error = self.post(agent, action) if kind == "post_order" else self.inspect(agent, action)
        elif not self.state.config.supply_commitments:
            error = "Supply commitments are disabled."
        elif kind == "reserve_order":
            error = self.reserve(agent, action)
        else:
            error = self.resolve(agent, action)
        if error:
            self.engine._invalid(agent, action, error)
        return ap - 1

    def available(self, agent, site_id):
        if site_id is None:
            return True
        site = self.state.structures.get(str(site_id))
        return (site and site.type == "market" and site.position == agent.position
                and site.is_complete and site.active and self.engine._can_access_structure(agent, site))

    def inspect(self, agent, action):
        site_id = action.get("market_id")
        if not self.available(agent, site_id):
            return "Visit an accessible active market to inspect its records."
        for field in ("since", "until", "offset"):
            if field in action and (type(action[field]) is not int or action[field] < 0):
                return "Use nonnegative integers for history filters."
        for field in ("agent_id", "item"):
            if field in action and not isinstance(action[field], str):
                return "Use text for item and agent filters."
        note = archive(self.state, site_id, agent.position, action)
        notes = self.state.market_notes.setdefault(agent.id, {})
        key = site_id or str(agent.position)
        notes.pop(key, None)
        notes[key] = note
        if len(notes) > 3:
            notes.pop(next(iter(notes)))
        self.engine.log_event("inspect_market", actor_id=agent.id, position=agent.position,
                              scope="private", message="Copied local market records.", data={"query": action})

    def post(self, agent, action):
        side = action.get("side")
        goods, payment = action.get("goods"), action.get("payment")
        lots, ttl = action.get("lots", 1), action.get("expires_in", 20)
        security = action.get("collateral", {})
        site_id = action.get("market_id")
        if side not in ("buy", "sell") or not valid_bundle(goods) or not valid_bundle(payment):
            return "Specify buy or sell, goods and payment as positive whole item counts."
        if type(lots) is not int or not 1 <= lots <= 20 or type(ttl) is not int or not 1 <= ttl <= 50:
            return "Specify 1–20 lots and a lifetime of 1–50 ticks."
        if security != {} and (not self.state.config.supply_commitments or side != "buy" or not valid_bundle(security)):
            return "Only reservable buy orders can require supplier collateral."
        if not self.available(agent, site_id):
            return "Post at an accessible active market."
        give, receive = (payment, goods) if side == "buy" else (goods, payment)
        escrow = scale(give, lots)
        if self.engine._missing(agent.inventory, escrow):
            return "Insufficient inventory to fund every lot."
        if site_id is not None:
            site = self.state.structures[site_id]
            usage = load(self.state, site)
            space = lots * (max(weight(give), weight(receive)) + weight(security))
            if usage["orders_in_use"] >= ORDER_LIMIT or usage["reserved_weight"] + space > site.capacity:
                return "Market order or storage capacity exceeded."
        agent.inventory.subtract(escrow)
        tid = f"trade-{self.state.next_trade_id}"
        self.state.next_trade_id += 1
        trade = TradeOffer(tid, agent.id, "any", Counter(give), Counter(receive), self.state.tick,
                           self.state.tick + ttl, lots_total=lots, lots_remaining=lots,
                           escrow_position=agent.position, side=side, market_id=site_id, security=Counter(security))
        self.state.trades[tid] = trade
        self.engine.log_event("offer_trade", actor_id=agent.id, position=agent.position,
                              message=f"{agent.name} posted {tid} ({side}).", data={"trade": trade.summary()})

    def release(self, trade, owner, items):
        """Return to hand here or leave protected pickup here. Never credit a distant bag."""
        if owner.alive and owner.position == trade.escrow_position and self.engine._can_carry_after_exchange(
                owner, remove={}, add=items):
            owner.inventory.update(items)
            return []
        ids = []
        for item, qty in items.items():
            pile = self.engine._create_item_pile(item, qty, trade.escrow_position, owner_id=owner.id)
            if owner.alive:
                pile.payment_for = trade.id
            ids.append(pile.id)
        return ids

    def fill(self, trade, agent, lots, commitment=None):
        poster = self.state.agents[trade.from_agent]
        if agent.position != trade.escrow_position:
            return "Visit the listed deposit tile."
        if not poster.alive:
            return "Order poster is unavailable."
        if not commitment and not self.available(agent, trade.market_id):
            return "Market unavailable or access denied."
        if type(lots) is not int or not 1 <= lots <= (commitment.lots if commitment else trade.lots_remaining):
            return "Requested lots are unavailable."
        take, bring = scale(trade.give, lots), scale(trade.receive, lots)
        if self.engine._missing(agent.inventory, bring):
            return "Missing the requested bundle."
        if not self.engine._can_carry_after_exchange(agent, remove=bring, add=take):
            return "Insufficient room after exchange."
        agent.inventory.subtract(bring)
        agent.inventory.update(take)
        piles = self.release(trade, poster, bring)
        if commitment:
            self.release(trade, agent, scale(trade.security, lots))
            self.finish(commitment, "completed")
        else:
            trade.lots_remaining -= lots
        trade.accepted_count += lots
        trade.accepted_by = agent.id
        self.update(trade)
        seller, buyer, goods, pay = ((agent, poster, bring, take) if trade.side == "buy"
                                     else (poster, agent, take, bring))
        for x, y in ((agent, poster), (poster, agent)):
            x.relationships[y.id] = x.relationships.get(y.id, 0) + 1
        tx = {"tick": self.state.tick, "trade_id": trade.id, "side": trade.side, "market_id": trade.market_id,
              "seller_id": seller.id, "buyer_id": buyer.id, "give": dict(goods), "receive": dict(pay),
              "market_scope": "local", "position": asdict(agent.position), "lots": lots,
              "lot_number": trade.accepted_count, "payment_piles": piles}
        if commitment:
            tx["commitment_id"] = commitment.id
        self.state.market_history.append(tx)
        self.engine.log_event("accept_trade", actor_id=agent.id, position=agent.position,
                              message=f"{agent.name} filled {lots} lot(s) of {trade.id}.",
                              data={"transaction": tx, "trade": trade.summary()}, recipients={poster.id})

    @staticmethod
    def update(trade):
        trade.escrow_released = not (trade.reserved or trade.lots_remaining)
        if not trade.lots_remaining:
            trade.status = ("reserved" if trade.reserved else
                            "accepted" if trade.accepted_count == trade.lots_total else "closed")

    def reserve(self, agent, action):
        trade = self.state.trades.get(str(action.get("trade_id")))
        lots = action.get("lots", 1)
        if not trade or trade.status != "open" or trade.side != "buy" or trade.from_agent == agent.id:
            return "Choose another agent's open buy order."
        if type(lots) is not int or not 1 <= lots <= trade.lots_remaining:
            return "Requested lots are unavailable."
        if trade.expires_tick <= self.state.tick or not self.state.agents[trade.from_agent].alive:
            return "The order is no longer reservable."
        if trade.market_id:
            site = self.state.structures[trade.market_id]
            if not site.active or not self.engine._can_access_structure(agent, site):
                return "Market unavailable or access denied."
        if agent.position.distance_to(trade.escrow_position) > notice_radius(self.state, trade):
            return "Order outside local notice range."
        if sum(c.status == "active" and c.supplier == agent.id
               for c in self.state.commitments.values()) >= SUPPLIER_LIMIT:
            return "At most three simultaneous supply commitments."
        security = scale(trade.security, lots)
        if security and (agent.position != trade.escrow_position or self.engine._missing(agent.inventory, security)):
            return "Deposit the full collateral at the order tile."
        agent.inventory.subtract(security)
        trade.lots_remaining -= lots
        trade.reserved += lots
        self.update(trade)
        cid = f"supply-{len(self.state.commitments) + 1}"
        c = SupplyCommitment(cid, trade.id, agent.id, lots, self.state.tick, trade.expires_tick)
        self.state.commitments[cid] = c
        self.record(c, "reserved")

    def record(self, c, outcome, actor=None):
        trade = self.state.trades[c.trade_id]
        self.engine.log_event("supply_" + outcome, actor_id=actor or c.supplier, position=trade.escrow_position,
                              message=f"{c.id} {outcome}.", recipients={trade.from_agent, c.supplier},
                              data={"commitment": commitment_record(self.state, c)})

    def finish(self, c, status):
        trade = self.state.trades[c.trade_id]
        c.status = status
        c.resolved_tick = self.state.tick
        trade.reserved -= c.lots
        if status != "completed":
            poster = self.state.agents[trade.from_agent]
            self.release(trade, poster, scale(trade.give, c.lots))
            owner = poster if status == "defaulted" else self.state.agents[c.supplier]
            self.release(trade, owner, scale(trade.security, c.lots))
        self.update(trade)
        self.record(c, status)

    def resolve(self, agent, action):
        c = self.state.commitments.get(str(action.get("commitment_id")))
        if not c or c.status != "active":
            return "No active commitment."
        trade = self.state.trades[c.trade_id]
        if action["type"] == "deliver_order":
            if agent.id != c.supplier:
                return "Only the supplier can deliver."
            return self.fill(trade, agent, c.lots, c)
        if agent.id not in (c.supplier, trade.from_agent):
            return "Only the two parties can request cancellation."
        if c.cancel_requested_by and c.cancel_requested_by != agent.id:
            self.finish(c, "cancelled")
        else:
            c.cancel_requested_by = agent.id
            self.record(c, "cancellation_requested", actor=agent.id)

    def expire(self):
        for c in self.state.commitments.values():
            if c.status != "active":
                continue
            trade = self.state.trades[c.trade_id]
            if not self.state.agents[trade.from_agent].alive or not self.state.agents[c.supplier].alive:
                self.finish(c, "void")
            elif c.deadline_tick <= self.state.tick:
                self.finish(c, "defaulted")


def notice_radius(state, trade):
    if trade.market_id:
        return state.config.visible_radius
    return max(state.config.visible_radius, state.config.trade_notice_radius or 8)
