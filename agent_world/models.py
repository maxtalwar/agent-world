"""Dataclasses for Agent World state."""

from __future__ import annotations

from collections import Counter
from dataclasses import fields, dataclass, field
from typing import Any

from agent_world.rules import RESOURCE_WEIGHTS

FOOD_RESERVE_MAX = 20
FOOD_RESERVE_START = 10
WATER_RESERVE_MAX = 20
WATER_RESERVE_START = 10
RESERVE_MAX = 30
RESERVE_START = 25
RESERVE_MAX_BY_NAME = {"food": FOOD_RESERVE_MAX, "water": WATER_RESERVE_MAX, "energy": RESERVE_MAX}


@dataclass(frozen=True, order=True)
class Position:
    x: int
    y: int

    def distance_to(self, other: "Position") -> int:
        return abs(self.x - other.x) + abs(self.y - other.y)

    def shifted(self, dx: int, dy: int) -> "Position":
        return Position(self.x + dx, self.y + dy)


@dataclass
class WorldConfig:
    width: int = 16
    height: int = 16
    seed: int = 1
    visible_radius: int = 2
    action_points_per_tick: int = 4
    max_memory: int = 50
    memory_char_budget: int = 2400
    memory_update_max_chars: int = 240
    recent_event_limit: int = 20
    default_carry_capacity: int = 10
    storage_capacity: int = 120
    food_reserve_start: int = FOOD_RESERVE_START
    food_reserve_max: int = FOOD_RESERVE_MAX
    water_reserve_start: int = WATER_RESERVE_START
    water_reserve_max: int = WATER_RESERVE_MAX
    energy_reserve_start: int = RESERVE_START
    energy_reserve_max: int = RESERVE_MAX
    survival_food_decay: int = 1
    survival_water_decay: int = 2
    survival_energy_decay: int = 1
    exhaustion_damage: int = 2
    carried_food_spoil_interval: int = 6
    carried_food_spoil_quantity: int = 1
    resource_base_multiplier: float = 1.0
    plains_food_regen: float = 0.01
    plains_fiber_regen: float = 0.03
    forest_wood_regen: float = 0.14
    forest_food_regen: float = 0.02
    forest_fiber_regen: float = 0.03
    mountain_stone_regen: float = 0.04
    mountain_ore_regen: float = 0.01
    water_water_regen: float = 0.7
    water_food_regen: float = 0.02
    wild_food_density: float = 0.35
    wild_fiber_density: float = 0.85
    starter_resource_radius: int = 1
    farm_food_added: int = 5
    farm_food_capacity: int = 24
    farm_passive_food_growth: int = 2
    geography_mode: str = "shared_oasis"
    specialization_mode: str = "generalists"
    economy_mode: str = "baseline"
    objective_mode: str = "neutral"
    world_revision: str = "current"
    action_feedback_mode: str = "baseline"
    transfer_kind_mode: str = "self_declared"
    # None selects the treatment default: one AP in commerce, free in baseline
    # and organic. Organic speech remains local, so this avoids suppressing
    # society formation merely because the action budget is coarse.
    communication_action_cost: int | None = None
    group_admin_action_cost: int | None = None
    # Experimental controls for the organic-world town ledger. The defaults
    # preserve the original affordance exactly: one action point, an empty
    # ledger, and the compact baseline description.
    town_ledger_action_cost: int = 1
    town_ledger_prompt_mode: str = "baseline"
    town_ledger_seed_mode: str = "none"
    town_ledger_output_mode: str = "action"
    # Frontier world variant: seasons, storms, exposure, roads, irrigation.
    # "classic" leaves every prior preset byte-identical.
    world_variant: str = "classic"
    season_length_ticks: int = 12
    winter_exposure_damage: int = 3
    storm_exposure_damage: int = 4
    # "off" leaves every prior recipe byte-identical. See hidden_world.py.
    hidden_world_mode: str = "off"
    # "off" leaves every prior recipe byte-identical. See INVESTMENT_RECIPES.
    investment_mode: str = "off"
    skill_yield_interval: int = 3
    skill_energy_interval: int = 4
    skill_bonus_cap: int = 2
    local_stalls: bool = False
    trade_notice_radius: int = 0
    practice_returns: bool = False
    productive_sites: bool = False
    regional_sites: bool = False
    concentrated_materials: bool = False
    recurring_inputs: bool = False
    standing_orders: bool = False
    market_layout: str = "none"
    build_markets: bool = False
    supply_commitments: bool = False
    physical_contracts: bool = False
    local_contracts: bool = False

    def __post_init__(self) -> None:
        if self.world_revision not in {"current", "frontier-v6"}:
            raise ValueError("Unsupported world_revision")
        import math
        for descriptor in fields(self):
            value = getattr(self, descriptor.name)
            annotation = str(descriptor.type)
            if value is None and "None" in annotation:
                continue
            if annotation == "int" or annotation == "int | None":
                if not isinstance(value, int) or isinstance(value, bool):
                    raise ValueError(f"{descriptor.name} must be an integer")
                if value < 0 and descriptor.name != "seed":
                    raise ValueError(f"{descriptor.name} cannot be negative")
            elif annotation == "float":
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                    raise ValueError(f"{descriptor.name} must be finite")
                if value < 0:
                    raise ValueError(f"{descriptor.name} cannot be negative")
        for name in ("width", "height", "action_points_per_tick", "season_length_ticks"):
            if getattr(self, name) < 1:
                raise ValueError(f"{name} must be positive")
        if self.hidden_world_mode not in {"off", "seeded-v1", "facts-v1", "shocks-v1", "seeded-v2", "seeded-v3", "shocks-v3", "shocks-soil-v3"}:
            raise ValueError(
                "hidden_world_mode must be off, seeded-v1, facts-v1, shocks-v1, seeded-v2, seeded-v3, "
                "shocks-v3, or shocks-soil-v3"
            )
        if self.investment_mode not in {"off", "invest-v1", "invest-v2"}:
            raise ValueError("investment_mode must be off, invest-v1, or invest-v2")
        if self.geography_mode not in {"shared_oasis", "dispersed"}:
            raise ValueError("geography_mode must be shared_oasis or dispersed")
        if self.specialization_mode not in {"generalists", "specialists"}:
            raise ValueError("specialization_mode must be generalists or specialists")
        if self.economy_mode not in {"baseline", "commerce", "organic"}:
            raise ValueError("economy_mode must be baseline, commerce, or organic")
        if self.concentrated_materials and not self.regional_sites:
            raise ValueError("concentrated_materials requires regional_sites")
        if self.regional_sites and not self.productive_sites:
            raise ValueError("regional_sites requires productive_sites")
        if self.market_layout not in ("none", "central", "regional"):
            raise ValueError("market_layout must be none, central or regional")
        if (self.market_layout != "none" or self.build_markets or self.supply_commitments) and not self.standing_orders:
            raise ValueError("Markets and supply commitments require standing_orders")
        for name in ("practice_returns", "productive_sites", "recurring_inputs",
                     "standing_orders", "build_markets", "supply_commitments",
                     "physical_contracts", "local_contracts", "regional_sites", "concentrated_materials"):
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f"{name} must be a boolean")
            if getattr(self, name) and (self.world_revision != "current" or self.economy_mode != "organic"):
                raise ValueError(f"{name} requires the current organic economy")
        if not isinstance(self.local_stalls, bool):
            raise ValueError("local_stalls must be a boolean")
        if (self.local_stalls or self.trade_notice_radius) and (
            self.economy_mode != "organic" or self.world_revision != "current"
        ):
            raise ValueError("Local stalls and trade notices require the current organic economy")
        if self.objective_mode not in {"neutral", "collective", "individual"}:
            raise ValueError("objective_mode must be neutral, collective, or individual")
        if self.transfer_kind_mode not in {"external", "self_declared"}:
            raise ValueError("transfer_kind_mode must be external or self_declared")
        if self.action_feedback_mode not in {"baseline", "causal", "minimal", "none"}:
            raise ValueError("action_feedback_mode must be baseline, causal, minimal, or none")
        if self.town_ledger_prompt_mode not in {
            "baseline", "legacy", "salient", "mandated", "bootstrap_one",
            "reflect", "private_value", "decision_rule", "perspective",
        }:
            raise ValueError(
                "town_ledger_prompt_mode must be baseline, legacy, salient, mandated, bootstrap_one, "
                "reflect, private_value, decision_rule, or perspective"
            )
        if self.town_ledger_seed_mode not in {"none", "demo", "peer_demo", "request"}:
            raise ValueError("town_ledger_seed_mode must be none, demo, peer_demo, or request")
        if self.town_ledger_output_mode not in {"action", "message", "disabled"}:
            raise ValueError("town_ledger_output_mode must be action, message, or disabled")
        if self.town_ledger_output_mode == "disabled" and self.town_ledger_seed_mode != "none":
            raise ValueError("Disabled town ledger requires town_ledger_seed_mode=none")
        if self.town_ledger_action_cost < 0:
            raise ValueError("town_ledger_action_cost cannot be negative")
        for name in ("communication_action_cost", "group_admin_action_cost"):
            value = getattr(self, name)
            if value is not None and value < 0:
                raise ValueError(f"{name} cannot be negative")

    def reserve_max_for(self, name: str) -> int:
        return {
            "food": self.food_reserve_max,
            "water": self.water_reserve_max,
            "energy": self.energy_reserve_max,
        }.get(name, self.energy_reserve_max)

    def regen_rate_for(self, terrain: str, resource: str) -> float:
        return {
            ("plains", "food"): self.plains_food_regen,
            ("plains", "fiber"): self.plains_fiber_regen,
            ("forest", "wood"): self.forest_wood_regen,
            ("forest", "food"): self.forest_food_regen,
            ("forest", "fiber"): self.forest_fiber_regen,
            ("mountain", "stone"): self.mountain_stone_regen,
            ("mountain", "ore"): self.mountain_ore_regen,
            ("water", "water"): self.water_water_regen,
            ("water", "food"): self.water_food_regen,
        }.get((terrain, resource), 0.0)

    def communication_cost(self) -> int:
        if self.communication_action_cost is not None:
            return self.communication_action_cost
        return 1 if self.economy_mode == "commerce" else 0

    def group_admin_cost(self) -> int:
        if self.group_admin_action_cost is not None:
            return self.group_admin_action_cost
        return 1 if self.economy_mode == "commerce" else 0


@dataclass
class Needs:
    food: int = FOOD_RESERVE_START
    water: int = WATER_RESERVE_START
    energy: int = RESERVE_START

    def as_dict(self) -> dict[str, int]:
        return {"food": self.food, "water": self.water, "energy": self.energy}

    def clamp(self) -> None:
        self.food = max(0, min(FOOD_RESERVE_MAX, self.food))
        self.water = max(0, min(WATER_RESERVE_MAX, self.water))
        self.energy = max(0, min(RESERVE_MAX, self.energy))


@dataclass
class Agent:
    id: str
    name: str
    position: Position
    inventory: Counter[str] = field(default_factory=Counter)
    needs: Needs = field(default_factory=Needs)
    skills: dict[str, int] = field(default_factory=dict)
    health: int = 100
    reputation: int = 0
    relationships: dict[str, int] = field(default_factory=dict)
    memory: list[str] = field(default_factory=list)
    equipped: set[str] = field(default_factory=set)
    equipment_durability: dict[str, int] = field(default_factory=dict)
    skill_progress: dict[str, float] = field(default_factory=dict)
    aptitudes: dict[str, float] = field(default_factory=dict)
    need_multipliers: dict[str, float] = field(default_factory=dict)
    specialty: str | None = None
    groups: set[str] = field(default_factory=set)
    alive: bool = True
    carry_capacity: int = 10

    def inventory_weight(self) -> int:
        return sum(RESOURCE_WEIGHTS.get(item, 1) * qty for item, qty in self.inventory.items())

    def exchange_weight(self, remove: dict[str, int], add: dict[str, int]) -> int:
        projected = Counter(self.inventory)
        projected.subtract(remove)
        projected.update(add)
        return sum(RESOURCE_WEIGHTS.get(item, 1) * max(0, qty) for item, qty in projected.items())

    def can_carry(self, item: str, quantity: int) -> bool:
        return self.inventory_weight() + RESOURCE_WEIGHTS.get(item, 1) * quantity <= self.carry_capacity

    def public_summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "position": {"x": self.position.x, "y": self.position.y},
            "health": self.health,
            "alive": self.alive,
            "reputation": self.reputation,
            "groups": sorted(self.groups),
            "visible_carry": self.visible_carry_summary(),
            "visible_condition": self.visible_condition_summary(),
        }

    def visible_carry_summary(self) -> dict[str, Any]:
        weight = self.inventory_weight()
        if weight <= 0:
            load = "empty"
        elif weight >= self.carry_capacity:
            load = "full"
        elif weight >= self.carry_capacity * 0.75:
            load = "heavy"
        elif weight >= self.carry_capacity * 0.35:
            load = "some"
        else:
            load = "light"
        return {
            "load": load,
            "resource_types": sorted(item for item, quantity in self.inventory.items() if quantity > 0),
        }

    def visible_condition_summary(self) -> dict[str, str]:
        return {
            "health": _condition_band(self.health, maximum=100),
            "hunger": _reserve_condition_band(self.needs.food, FOOD_RESERVE_MAX),
            "thirst": _reserve_condition_band(self.needs.water, WATER_RESERVE_MAX),
            "energy": _reserve_condition_band(self.needs.energy, RESERVE_MAX),
        }


def _condition_band(value: int, maximum: int) -> str:
    ratio = value / maximum if maximum > 0 else 0
    if ratio <= 0:
        return "critical"
    if ratio <= 0.25:
        return "bad"
    if ratio <= 0.5:
        return "strained"
    if ratio < 1:
        return "reduced"
    return "ok"


def _reserve_condition_band(value: int, maximum: int) -> str:
    if value <= 0:
        return "critical"
    ratio = value / maximum if maximum > 0 else 0
    if ratio <= 0.25:
        return "low"
    if ratio <= 0.5:
        return "strained"
    return "ok"


@dataclass
class ItemPile:
    id: str
    item: str
    quantity: int
    position: Position
    owner_id: str | None = None
    payment_for: str | None = None

    def public_summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "item": self.item,
            "quantity": self.quantity,
            **({"payment_for": self.payment_for} if self.payment_for else {}),
            "owner_id": self.owner_id,
        }


@dataclass
class Structure:
    id: str
    type: str
    position: Position
    owner_id: str
    inventory: Counter[str] = field(default_factory=Counter)
    access: set[str] = field(default_factory=set)
    durability: int = 100
    capacity: int = 120
    status: str = "complete"
    remaining_inputs: Counter[str] = field(default_factory=Counter)
    contributors: set[str] = field(default_factory=set)
    # Integer recipe-completion credits, not prices or offline accounting units.
    contribution_units: Counter[str] = field(default_factory=Counter)
    public_access: bool = False
    access_fee: Counter[str] = field(default_factory=Counter)
    treasury: Counter[str] = field(default_factory=Counter)
    upkeep_reserve: Counter[str] = field(default_factory=Counter)
    dividend_credits: dict[str, Counter[str]] = field(default_factory=dict)
    uses_per_tick: int = 0
    uses_remaining: int = 0
    active: bool = True
    upkeep: Counter[str] = field(default_factory=Counter)
    upkeep_interval: int = 0
    last_upkeep_tick: int = 0
    total_uses: int = 0
    upkeep_cycle: tuple[str, ...] = ()

    def advance_upkeep(self) -> None:
        if self.upkeep_cycle:
            self.upkeep_cycle = self.upkeep_cycle[1:] + self.upkeep_cycle[:1]
            self.upkeep = Counter({self.upkeep_cycle[0]: 1})

    @property
    def is_complete(self) -> bool:
        return self.status == "complete"

    def inventory_weight(self) -> int:
        return sum(RESOURCE_WEIGHTS.get(item, 1) * qty for item, qty in self.inventory.items())

    def public_summary(self, include_inventory: bool = False) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": self.id,
            "type": self.type,
            "position": {"x": self.position.x, "y": self.position.y},
            "owner_id": self.owner_id,
            "durability": self.durability,
            "capacity": self.capacity,
            "stored_weight": self.inventory_weight(),
            "status": self.status,
            "contributors": sorted(self.contributors),
            "contributor_shares": self.contributor_shares(),
            "public_access": self.public_access,
            "access_fee": dict(self.access_fee),
            "uses_remaining": self.uses_remaining,
            "uses_per_tick": self.uses_per_tick,
            "active": self.active,
            "upkeep": dict(self.upkeep),
            "upkeep_interval": self.upkeep_interval,
            "treasury": dict(self.treasury),
            "upkeep_reserve": dict(self.upkeep_reserve),
            "dividend_credits": {
                agent_id: dict(credits)
                for agent_id, credits in sorted(self.dividend_credits.items())
            },
        }
        if self.upkeep_cycle:
            data["upkeep_cycle"] = list(self.upkeep_cycle)
            if self.is_complete and self.active:
                data["next_upkeep_tick"] = self.last_upkeep_tick + self.upkeep_interval
        if not self.is_complete:
            data["remaining_inputs"] = {item: qty for item, qty in self.remaining_inputs.items() if qty > 0}
        if include_inventory:
            data["inventory"] = dict(self.inventory)
        return data

    def contributor_shares(self) -> dict[str, float]:
        total = sum(max(0, units) for units in self.contribution_units.values())
        if total <= 0:
            return {}
        return {
            agent_id: round(max(0, units) / total, 4)
            for agent_id, units in sorted(self.contribution_units.items())
            if units > 0
        }


@dataclass
class Tile:
    terrain: str
    resources: Counter[str] = field(default_factory=Counter)
    item_pile_ids: list[str] = field(default_factory=list)
    structure_ids: list[str] = field(default_factory=list)
    claimed_by: str | None = None
    access: set[str] = field(default_factory=set)
    site_bonus: tuple[str, ...] = ()
    material_regrowth: float = 1.0

    def public_summary(self, include_private: bool = False) -> dict[str, Any]:
        data: dict[str, Any] = {
            "terrain": self.terrain,
            "resources": dict(self.resources),
            "claimed_by": self.claimed_by,
            "structures": list(self.structure_ids),
            "item_piles": list(self.item_pile_ids),
        }
        if self.material_regrowth != 1.0:
            data["material_regrowth"] = self.material_regrowth
        if self.site_bonus:
            data["site_bonus"] = list(self.site_bonus)
        if include_private:
            data["access"] = sorted(self.access)
        return data


@dataclass
class TradeOffer:
    id: str
    from_agent: str
    to_agent: str
    give: Counter[str]
    receive: Counter[str]
    created_tick: int
    expires_tick: int
    status: str = "open"
    accepted_by: str | None = None
    escrow_released: bool = False
    market_scope: str = "local"
    lots_total: int = 1
    lots_remaining: int = 1
    accepted_count: int = 0
    # Organic exchange always requires the buyer at the deposit site.
    escrow_position: Position | None = None
    side: str | None = None
    market_id: str | None = None
    security: Counter[str] = field(default_factory=Counter)
    reserved: int = 0

    def summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "from_agent": self.from_agent,
            "to_agent": self.to_agent,
            "public": self.to_agent == "any",
            "accepted_by": self.accepted_by,
            "escrowed": not self.escrow_released,
            "give": dict(self.give),
            "receive": dict(self.receive),
            "created_tick": self.created_tick,
            "expires_tick": self.expires_tick,
            "status": self.status,
            "market_scope": self.market_scope,
            "standing": bool(self.side) or self.lots_total > 1,
            **({"side": self.side, "market_id": self.market_id, "reserved": self.reserved,
                "collateral_per_lot": dict(self.security)} if self.side else {}),
            "lots_total": self.lots_total,
            "lots_remaining": self.lots_remaining,
            "accepted_count": self.accepted_count,
            "escrow_position": None
            if self.escrow_position is None
            else {"x": self.escrow_position.x, "y": self.escrow_position.y},
        }


@dataclass
class SupplyCommitment:
    id: str
    trade_id: str
    supplier: str
    lots: int
    created_tick: int
    deadline_tick: int
    status: str = "active"
    resolved_tick: int | None = None
    cancel_requested_by: str | None = None


@dataclass
class CreditContract:
    id: str
    lender_id: str
    borrower_id: str
    advance: Counter[str]
    repayment: Counter[str]
    collateral: Counter[str]
    created_tick: int
    due_in: int
    offer_expires_tick: int
    due_tick: int | None = None
    status: str = "offered"
    advance_released: bool = False
    collateral_released: bool = False

    def summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "lender_id": self.lender_id,
            "borrower_id": self.borrower_id,
            "advance": dict(self.advance),
            "repayment": dict(self.repayment),
            "collateral": dict(self.collateral),
            "created_tick": self.created_tick,
            "due_in": self.due_in,
            "offer_expires_tick": self.offer_expires_tick,
            "due_tick": self.due_tick,
            "status": self.status,
        }


@dataclass
class DeliveryContract:
    id: str
    proposer_id: str
    counterparty_id: str
    give: Counter[str]
    receive: Counter[str]
    collateral: Counter[str]
    created_tick: int
    deadline_tick: int
    proposal_expires_tick: int
    status: str = "proposed"
    buyer_id: str | None = None
    posted_at: Position | None = None

    def visible_to(self, agent: Agent, config: WorldConfig) -> bool:
        if agent.id in (self.proposer_id, self.buyer_id):
            return True
        if config.local_contracts:
            return (self.status == "proposed" and self.counterparty_id in ("open", agent.id)
                    and self.posted_at is not None
                    and agent.position.distance_to(self.posted_at) <= config.visible_radius)
        return not config.standing_orders or self.counterparty_id in ("open", agent.id)

    def summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "proposer_id": self.proposer_id,
            **({"posted_at": {"x": self.posted_at.x, "y": self.posted_at.y}} if self.posted_at else {}),
            "counterparty": self.counterparty_id,
            "open": self.counterparty_id == "open",
            "buyer_id": self.buyer_id,
            "give": dict(self.give),
            "receive": dict(self.receive),
            "collateral": dict(self.collateral),
            "created_tick": self.created_tick,
            "deadline_tick": self.deadline_tick,
            "proposal_expires_tick": self.proposal_expires_tick,
            "status": self.status,
        }


@dataclass
class Group:
    id: str
    name: str
    founder_id: str
    members: set[str] = field(default_factory=set)
    invited: set[str] = field(default_factory=set)
    rules: list[str] = field(default_factory=list)
    agreements: list[dict[str, Any]] = field(default_factory=list)

    def summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "founder_id": self.founder_id,
            "members": sorted(self.members),
            "invited": sorted(self.invited),
            "rules": list(self.rules),
            "agreements": list(self.agreements),
        }


@dataclass
class Event:
    tick: int
    type: str
    actor_id: str | None = None
    position: Position | None = None
    message: str = ""
    data: dict[str, Any] = field(default_factory=dict)
    scope: str = "local"
    recipients: set[str] = field(default_factory=set)

    def to_dict(self) -> dict[str, Any]:
        return {
            "tick": self.tick,
            "type": self.type,
            "actor_id": self.actor_id,
            "position": None
            if self.position is None
            else {"x": self.position.x, "y": self.position.y},
            "message": self.message,
            "data": self.data,
            "scope": self.scope,
            "recipients": sorted(self.recipients),
        }


@dataclass
class AgentDecision:
    intent: str = ""
    actions: list[dict[str, Any]] = field(default_factory=list)
    messages: list[dict[str, Any]] = field(default_factory=list)
    memory_updates: list[str] = field(default_factory=list)
    # Internal adapter outcome; model JSON must never set this field.
    failure_kind: str | None = None

    @classmethod
    def from_json_like(cls, value: Any) -> "AgentDecision":
        if isinstance(value, AgentDecision):
            return value
        if not isinstance(value, dict):
            return cls(intent="Invalid response shape", actions=[{"type": "wait"}], failure_kind="model_output")
        actions = value.get("actions", [])
        messages = value.get("messages", [])
        memory_updates = value.get("memory_updates", [])
        if not isinstance(actions, list):
            actions = [{"type": "wait"}]
        if not isinstance(messages, list):
            messages = []
        if not isinstance(memory_updates, list):
            memory_updates = []
        return cls(
            intent=str(value.get("intent", ""))[:500],
            actions=[_normalize_action(a) for a in actions if isinstance(a, dict)],
            messages=[m for m in messages if isinstance(m, dict)],
            memory_updates=[str(m)[:500] for m in memory_updates],
        )


@dataclass
class WorldState:
    config: WorldConfig
    tick: int
    tiles: list[list[Tile]]
    agents: dict[str, Agent] = field(default_factory=dict)
    item_piles: dict[str, ItemPile] = field(default_factory=dict)
    structures: dict[str, Structure] = field(default_factory=dict)
    trades: dict[str, TradeOffer] = field(default_factory=dict)
    contracts: dict[str, CreditContract | DeliveryContract] = field(default_factory=dict)
    market_history: list[dict[str, Any]] = field(default_factory=list)
    groups: dict[str, Group] = field(default_factory=dict)
    events: list[Event] = field(default_factory=list)
    next_item_id: int = 1
    next_structure_id: int = 1
    next_trade_id: int = 1
    next_contract_id: int = 1
    next_group_id: int = 1
    build_ready_ever: set[str] = field(default_factory=set)
    capacity_samples: list[dict[str, int]] = field(default_factory=list)
    commitments: dict[str, SupplyCommitment] = field(default_factory=dict)
    market_notes: dict[str, dict[str, Any]] = field(default_factory=dict)

    def tile_at(self, position: Position) -> Tile:
        return self.tiles[position.y][position.x]


def _normalize_action(action: dict[str, Any]) -> dict[str, Any]:
    """Accept the old fields-wrapper shape while preserving the flat action contract."""

    fields = action.get("fields")
    if not isinstance(fields, dict):
        return action
    normalized = {key: value for key, value in action.items() if key != "fields"}
    for key, value in fields.items():
        normalized.setdefault(str(key), value)
    return normalized
