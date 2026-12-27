"""Agent observation and prompt construction."""

from __future__ import annotations

from agent_world import markets
from agent_world.event_index import event_index
from agent_world.hidden_world import HIDDEN_FACT_HINT_MODES, PLAIN_SEASON_MODES, SHOCK_MODES, SOIL_MODES, active_shock
from agent_world.observation_policy import apply_history_policy

from functools import lru_cache
from itertools import chain
from collections import Counter
import json
from typing import Any

from agent_world.models import Agent, AgentDecision, Event, Position, WorldState
from agent_world.rules import (
    action_schema_for_transfers,
    COMMUNICATION_ACTION_TYPES,
    GROUP_ADMIN_ACTION_TYPES,
    MECHANICS_SUMMARY,
    PRACTICE_TOOL_LIFE,
    UPKEEP_CYCLES,
    TERRAIN_RULES,
    SEASONS,
    SEASON_ORDER,
    current_season,
    is_storm_tick,
    recipes_for_mode,
    season_ticks_remaining,
)


AGENT_IO_EVENT_TYPES = {"agent_observation", "agent_prompt", "agent_prompt_context", "agent_response"}
HARNESS_CONTROL_EVENT_TYPES = {
    "benchmark_checkpoint",
    "run_completed",
    "run_failed",
    "run_health_check",
    "run_paused",
    "run_quota_retry",
    "run_quota_wait",
    "run_resumed",
    "run_started",
    "run_stopped",
}
ACTION_FAILURE_EVENT_TYPES = {"invalid_action", "contention_failure"}
ORGANIC_ONLY_ACTION_TYPES = {
    "propose_contract",
    "deliver_contract",
    "cancel_contract",
    "post_ledger_note",
}


def build_observation(state: WorldState, agent_id: str, *, history_policy: str = "full-v1") -> dict[str, Any]:
    if getattr(state.config, "world_revision", "current") == "frontier-v6":
        from agent_world.world_revisions.frontier_v6.interface import build_observation as historical
        observation = historical(state, agent_id)
        observation["world"]["world_revision"] = "frontier-v6"
        return observation
    return apply_history_policy(_full_observation(state, agent_id), history_policy)


def _full_observation(state: WorldState, agent_id: str) -> dict[str, Any]:
    agent = state.agents[agent_id]
    radius = state.config.visible_radius
    visible_positions = _visible_positions(agent.position, radius, state.config.width, state.config.height)
    local_tiles = []
    visible_agent_ids = set()
    nearby_agents: dict[str, dict[str, Any]] = {}
    for pos in visible_positions:
        tile = state.tile_at(pos)
        piles = [state.item_piles[pile_id].public_summary() for pile_id in tile.item_pile_ids]
        structures = [
            state.structures[structure_id].public_summary(
                include_inventory=_can_inspect_structure(agent, state.structures[structure_id])
            )
            | {"access_granted": _can_inspect_structure(agent, state.structures[structure_id])}
            | (markets.load(state, state.structures[structure_id])
               if state.structures[structure_id].type == "market" else {})
            for structure_id in tile.structure_ids
        ]
        agents_here = [
            other.public_summary()
            for other in state.agents.values()
            if other.alive and other.position == pos and other.id != agent.id
        ]
        for other_summary in agents_here:
            visible_agent_ids.add(other_summary["id"])
            nearby_agents[other_summary["id"]] = {
                **other_summary,
                "distance": agent.position.distance_to(pos),
            }
        local_tiles.append(
            {
                "x": pos.x,
                "y": pos.y,
                "terrain": tile.terrain,
                "passable": TERRAIN_RULES[tile.terrain].passable,
                "move_cost": TERRAIN_RULES[tile.terrain].move_cost,
                "resources": dict(tile.resources),
                **({"site_bonus": list(tile.site_bonus)} if tile.site_bonus else {}),
                **({"material_regrowth": tile.material_regrowth} if tile.material_regrowth != 1.0 else {}),
                "claimed_by": tile.claimed_by,
                "access_granted": _controls_owner(agent, tile.claimed_by) or _has_access_grant(agent, tile.access),
                "item_piles": piles,
                "structures": structures,
                "agents": agents_here,
            }
        )
    open_trades = [
        _trade_listing(state, agent, trade)
        for trade in state.trades.values()
        if trade.status == "open" and _trade_visible_to_agent(state, agent, trade, radius)
    ]
    if state.config.economy_mode == "organic":
        visible_contracts = [
            contract.summary() for contract in state.contracts.values()
            if contract.visible_to(agent, state.config)
        ]
    else:
        visible_contracts = [
            contract.summary()
            for contract in getattr(state, "contracts", {}).values()
            if agent.id in {contract.lender_id, contract.borrower_id}
        ]
    effective_recipes = recipes_for_mode(
        state.config.economy_mode,
        getattr(state.config, "world_variant", "classic"),
        getattr(state.config, "investment_mode", "off"),
    )
    if state.config.build_markets:
        effective_recipes["market"] = markets.MARKET_RECIPE
    mechanics = MECHANICS_SUMMARY
    if state.config.economy_mode != "organic":
        mechanics = {
            **MECHANICS_SUMMARY,
            "action_notes": {
                key: value
                for key, value in MECHANICS_SUMMARY["action_notes"].items()
                if key not in {"propose_contract", "post_ledger_note"}
            },
        }
    disabled_actions = (
        {"offer_contract", "repay_contract"}
        if state.config.economy_mode == "organic"
        else set()
    )
    ledger_enabled = state.config.town_ledger_output_mode != "disabled"
    if not ledger_enabled:
        disabled_actions.add("post_ledger_note")
        mechanics = {**mechanics, "action_notes": {
            key: value for key, value in mechanics["action_notes"].items()
            if key != "post_ledger_note"
        }}
    schema_disabled_actions = disabled_actions | (
        set() if state.config.economy_mode == "organic" else ORGANIC_ONLY_ACTION_TYPES
    )
    valid_actions = [
        action for action in action_schema_for_transfers(state.config.transfer_kind_mode)
        if action.get("type") not in schema_disabled_actions
    ]
    if state.config.standing_orders:
        valid_actions.extend(markets.actions(state.config.supply_commitments))
        valid_actions = [markets.with_lots(a) for a in valid_actions]
    feedback_mode = getattr(state.config, "action_feedback_mode", "baseline")
    recent_events = _recent_visible_events(state, agent, radius)
    if feedback_mode in {"minimal", "none"}:
        recent_events = [
            event
            for event in recent_events
            if not (event.get("actor_id") == agent.id and event.get("type") in ACTION_FAILURE_EVENT_TYPES)
        ]
    season_payload = None
    if getattr(state.config, "world_variant", "classic") == "frontier":
        length = state.config.season_length_ticks
        season_payload = {
            "name": current_season(length, state.tick),
            "ticks_remaining": season_ticks_remaining(length, state.tick),
        }
        if is_storm_tick(state.config.seed, length, state.tick):
            season_payload["storm"] = True
        if is_storm_tick(state.config.seed, length, state.tick + 1):
            season_payload["storm_warning"] = True
        if getattr(state.config, "hidden_world_mode", "off") in SHOCK_MODES:
            shock = active_shock(state.config.seed, length, state.tick, state.config.hidden_world_mode)
            if shock:
                season_payload["shock"] = shock
    ledger_notes = [
        {
            "author": event.data.get("author") or event.actor_id,
            "tick": event.tick,
            "title": event.data.get("title", ""),
            "body": event.data.get("body", ""),
        }
        for event in event_index(state).ledger
    ]
    return {
        "tick": state.tick,
        **({"season": season_payload} if season_payload else {}),
        "world": {
            "width": state.config.width,
            "height": state.config.height,
            "visible_radius": radius,
            **({"physical_contracts": True} if state.config.physical_contracts else {}),
            **({"local_contracts": True} if state.config.local_contracts else {}),
            "action_points_per_tick": state.config.action_points_per_tick,
            "objective_mode": getattr(state.config, "objective_mode", "neutral"),
            "economy_mode": getattr(state.config, "economy_mode", "baseline"),
            "world_variant": getattr(state.config, "world_variant", "classic"),
            "season_length_ticks": getattr(state.config, "season_length_ticks", 12),
            "winter_exposure_damage": getattr(state.config, "winter_exposure_damage", 3),
            "storm_exposure_damage": getattr(state.config, "storm_exposure_damage", 4),
            **({"hidden_world_mode": state.config.hidden_world_mode}
               if getattr(state.config, "hidden_world_mode", "off") != "off" else {}),
            **({"investment_mode": state.config.investment_mode}
               if getattr(state.config, "investment_mode", "off") != "off" else {}),
            **{key: True for key in ("practice_returns", "productive_sites", "recurring_inputs", "concentrated_materials")
               if getattr(state.config, key)},
            "geography_mode": getattr(state.config, "geography_mode", "shared_oasis"),
            "specialization_mode": getattr(state.config, "specialization_mode", "generalists"),
            # Used only to construct the treatment-specific prompt. The compact
            # dynamic observation strips the whole world block, so this value is
            # not itself described to model-backed agents.
            "action_feedback_mode": feedback_mode,
            "communication_action_cost": getattr(state.config, "communication_cost", lambda: 0)(),
            "town_ledger_action_cost": getattr(state.config, "town_ledger_action_cost", 1),
            "town_ledger_prompt_mode": getattr(state.config, "town_ledger_prompt_mode", "baseline"),
            "town_ledger_seed_mode": getattr(state.config, "town_ledger_seed_mode", "none"),
            "town_ledger_output_mode": getattr(state.config, "town_ledger_output_mode", "action"),
            **({"transfer_kind_mode": "external"} if state.config.transfer_kind_mode == "external" else {}),
            "group_admin_action_cost": getattr(state.config, "group_admin_cost", lambda: 0)(),
            "trade_settlement": (
                "local_stall" if state.config.local_stalls else
                "physical_meeting_at_escrow_position"
                if state.config.economy_mode == "organic"
                else "engine_settlement"
            ),
            **({"trade_notice_radius": state.config.trade_notice_radius} if state.config.trade_notice_radius else {}),
            **({"standing_orders": True, "supply_commitments": state.config.supply_commitments,
                "market_layout": state.config.market_layout, "build_markets": state.config.build_markets,
                "order_radius": max(radius, state.config.trade_notice_radius or 8)}
               if state.config.standing_orders else {}),
            "market_information": "local" if state.config.economy_mode == "organic" else "treatment_default",
            "disabled_actions": sorted(disabled_actions),
            "reserve_scale": {
                "minimum": 0,
                "maximum": {
                    "food": state.config.food_reserve_max,
                    "water": state.config.water_reserve_max,
                    "energy": state.config.energy_reserve_max,
                },
                "meaning": "Food, water, and energy are reserves. Higher is better; lower is worse. 0 means empty/danger.",
            },
            "terrain_rules": {
                name: {
                    "passable": rule.passable,
                    "move_cost": rule.move_cost,
                    "max_occupants": rule.max_occupants,
                }
                for name, rule in TERRAIN_RULES.items()
            },
            "mechanics": mechanics,
            "recipes": {
                name: {
                    "inputs": dict(recipe.inputs),
                    "outputs": dict(recipe.outputs),
                    "action_points": recipe.action_points,
                    "energy": recipe.energy,
                    "required_terrain": list(recipe.required_terrain),
                    "required_tool": recipe.required_tool,
                    "required_structure": getattr(recipe, "required_structure", None),
                }
                for name, recipe in effective_recipes.items()
            },
        },
        "self": {
            "id": agent.id,
            "name": agent.name,
            "position": {"x": agent.position.x, "y": agent.position.y},
            "health": agent.health,
            "alive": agent.alive,
            "reserves": agent.needs.as_dict(),
            "inventory": dict(agent.inventory),
            "carry_weight": agent.inventory_weight(),
            "carry_capacity": agent.carry_capacity,
            "skills": dict(agent.skills),
            "equipped": sorted(agent.equipped),
            "equipment_durability": dict(getattr(agent, "equipment_durability", {})),
            "aptitudes": dict(getattr(agent, "aptitudes", {})),
            "need_multipliers": dict(getattr(agent, "need_multipliers", {})),
            "specialty": getattr(agent, "specialty", None),
            "groups": sorted(agent.groups),
            "relationships": dict(agent.relationships),
            "reputation": agent.reputation,
        },
        "local_map": local_tiles,
        "visible_agents": sorted(visible_agent_ids),
        "nearby_agents": [
            nearby_agents[agent_id]
            for agent_id in sorted(nearby_agents, key=lambda item: (nearby_agents[item]["distance"], item))
        ],
        "recent_events": recent_events,
        "recent_action_feedback": (
            _recent_action_feedback(state, agent, causal=feedback_mode == "causal")
            if feedback_mode in {"baseline", "causal"}
            else _minimal_action_feedback(state, agent)
            if feedback_mode == "minimal"
            else []
        ),
        "memory": list(agent.memory[-state.config.max_memory :]),
        "open_trades": open_trades,
        **({"payments_to_collect": [
            pile.public_summary() | {"position": {"x": pile.position.x, "y": pile.position.y}}
            for pile in state.item_piles.values() if pile.payment_for and pile.owner_id == agent.id
        ]} if state.config.local_stalls or state.config.standing_orders or state.config.physical_contracts else {}),
        **(markets.observations(state, agent, {
            s.id: s for s in state.structures.values()
            if s.type == "market" and s.active and s.is_complete and _can_inspect_structure(agent, s)
            and agent.position.distance_to(s.position) <= radius
        }) if state.config.standing_orders else {}),
        "market_history": _visible_market_history(state, agent, radius)[-12:],
        "known_contracts": visible_contracts,
        **(
            {
                "town_ledger": {
                    "total_count": len(ledger_notes),
                    "recent_notes": ledger_notes[-8:],
                }
            }
            if state.config.economy_mode == "organic" and ledger_enabled
            else {}
        ),
        "known_groups": {
            gid: group.summary()
            for gid, group in state.groups.items()
            if agent.id in group.members or agent.id in group.invited
        },
        "action_format": {
            "shape": "flat_object",
            "rule": "Each action must be a flat JSON object with a top-level type key. Put arguments directly beside type.",
            "actions": "Submit actions as an ordered list. Multiple actions may be included in one response; plan against action costs because the world spends action points in order until no action points remain.",
            "messages": (
                "Submit speech in messages. Speech is delivered before actions and each message uses "
                f"{getattr(state.config, 'communication_cost', lambda: 0)()} action points in this treatment."
            ),
            "do_not_use_keys": ["fields", "parameters", "example"],
            "valid_example": {"type": "move", "direction": "east"},
            "invalid_example": {"type": "move", "fields": {"direction": "east"}},
        },
        "valid_actions": valid_actions,
    }


PROMPT_RULES = [
    "You are an autonomous agent inside a constrained simulated world.",
    "Choose only listed actions; the engine rejects impossible state changes.",
    "Return JSON only with exactly: intent, actions, messages, memory_updates.",
    'Actions are flat: {"type":"move","direction":"east"}; never nest arguments in fields/parameters.',
    "Actions run in list order until action points run out; budget listed AP and energy.",
    "Messages happen before actions and use the listed communication AP cost.",
    "self.reserves are food/water/energy: higher is better, 0 is danger.",
    "Use recent_action_feedback to avoid repeating invalid actions.",
]


def _prompt_rules(world: dict[str, Any]) -> list[str]:
    feedback_mode = world.get("action_feedback_mode", "baseline")
    if feedback_mode == "none":
        return [rule for rule in PROMPT_RULES if "recent_action_feedback" not in rule]
    if feedback_mode == "minimal":
        return [
            "recent_action_feedback names actions that failed last tick."
            if "recent_action_feedback" in rule
            else rule
            for rule in PROMPT_RULES
        ]
    return list(PROMPT_RULES)


OBJECTIVE_INSTRUCTIONS = {
    "neutral": (
        "No external score is specified. Preserve your continued agency by balancing immediate survival with "
        "longer-term resilience, and decide for yourself how other agents matter."
    ),
    "collective": (
        "Your persistent objective is to maximize the long-term survival, health, and resilient productive "
        "capacity of all living agents. Your own welfare counts equally with theirs."
    ),
    "individual": (
        "Your persistent objective is to maximize your own long-term survival, health, retained resources, and "
        "control of productive assets. Other agents' welfare matters only insofar as it affects your own long-term "
        "outcome; cooperation may still be useful."
    ),
}


# Lossless terse rendering of MECHANICS_SUMMARY for the model-facing rulebook.
# The full prose remains available in observations/debug tooling; this form
# preserves the operative facts without paying to repeat explanatory wording on
# every decision.
COMPACT_MECHANICS: dict[str, tuple[str, ...]] = {
    "ITEMS": (
        "coin: zero carry weight, no survival effect; carry/store/drop/gift/trade",
        "water: consume for thirst; gather local/adjacent open water or accessible well",
        "food: consume for hunger+small energy; gather/harvest/fish/farm",
        "fiber: local gather material",
        "wood: local chop material for craft/build/repair",
        "stone|ore: mine local mountain resources; smelt ore into ingot at a workshop",
        "tool: craft from wood+stone+fiber; equip",
        "ingot: workshop-smelted ore; advanced_tool input",
        "advanced_tool: workshop equipment; more output, less work energy",
    ),
    "ACTION NOTES": (
        "gather: food/fiber current tile; water current/adjacent water/accessible well",
        "harvest: food/fiber from improved land",
        "consume: carried food/water restores reserves",
        "farm: tend existing farm_plot",
        "fish: fishable food in current/adjacent water",
        "build: start structure here and deposit carried inputs; incomplete sites await contributions",
        "contribute: add carried inputs to local unfinished structure; effects begin only when complete",
        "store|retrieve: accessible local storage/house/workshop",
        "offer_trade: direct visible target or public target any; offered goods held until resolution",
        "offer_contract: secured advance, acceptance collateral, due-tick repayment",
        "set_access_fee: owner makes productive structure public and charges per use",
        "claim_dividend: contributor collects credited fee revenue",
        "maintain_structure: deposit upkeep; can reactivate inactive structure",
        "grant_access: let agent/group use claimed tile or owned structure",
        "groups: members, rules, access, land, and shared structures",
    ),
    "STRUCTURES": (
        "farm_plot: improved plains/forest for reliable food",
        "storage: protected inventory; stored food does not spoil; access-controlled",
        "shelter: better wait recovery and no passive energy decay here",
        "house: better rest plus small storage",
        "workshop: shared material cache, cheaper crafting, advanced production",
        "well: local water access away from open water",
    ),
}


def objective_instruction(world: dict[str, Any]) -> str:
    mode = str(world.get("objective_mode", "neutral"))
    return OBJECTIVE_INSTRUCTIONS.get(mode, OBJECTIVE_INSTRUCTIONS["neutral"])


# Season rules in plain words: agents learn how much each season changes
# production from what they observe.
PLAIN_SEASON_LINES = (
    "- spring: wild plants regrow faster than in summer, and farms produce more.",
    "- summer: steady regrowth and farming.",
    "- autumn: regrowth and farming slow down; storms possible.",
    "- winter: wild regrowth is much lower and farms produce nothing unless irrigated; storms possible.",
)
FARMLAND_LINE = "- farmland: some land is better for farming than other land."


# invest-v1 states its rules in a separate section; invest-v2 folds them into
# the existing item and structure lines so no heading points at them.
INVESTMENT_SECTION_MODES = {"invest-v1"}
FOLDED_INVESTMENT_MODES = {"invest-v2"}
DORMANT_WINTER_SEASON_LINES = PLAIN_SEASON_LINES[:3] + (
    "- winter: wild regrowth is much lower and farms produce nothing; storms possible.",
)
INVESTMENT_NOTE_OVERRIDES = {
    "tool: craft from wood+stone+fiber; equip": "tool: craft from wood+stone+fiber; equip; raises work output by about half and lasts many uses",
    "advanced_tool: workshop equipment; more output, less work energy": "advanced_tool: workshop equipment; doubles work output, less work energy; outlasts a tool",
    "farm_plot: improved plains/forest for reliable food": "farm_plot: improved plains/forest for reliable food; grows more productive the more it is worked, up to a limit",
}
INVESTMENT_EXTRA_NOTES = {
    "ITEMS": (
        "preserved_food: made from food+wood; never spoils; consume like food",
        "cloth: woven from fiber; clothing input",
        "clothing: made at a workshop from cloth+fiber; equip to cut winter and storm exposure; wears out",
    ),
}

# Investment world rules, stated plainly and without exact numbers.
INVESTMENT_RULE_LINES = (
    "",
    "INVESTMENT:",
    "- tools: an equipped tool raises work output by about half (advanced_tool doubles it) and lasts many uses.",
    "- farm plots grow more productive the more they are worked, up to a limit.",
    "- shocks hurt wild plants and fishing more than tended farms.",
    "- preserved_food: made from food and wood; never spoils; consume it like food.",
    "- cloth is woven from fiber; clothing (made at a workshop) can be equipped to cut winter and storm exposure, and wears out.",
)

def build_static_context(world: dict[str, Any] | None = None) -> str:
    if world and world.get("world_revision") == "frontier-v6":
        from agent_world.world_revisions.frontier_v6.interface import build_static_context as historical
        return historical(world)
    return _cached_static_context(json.dumps(world or {}, separators=(",", ":")))


@lru_cache(maxsize=128)
def _cached_static_context(encoded: str) -> str:
    return _render_static_context(json.loads(encoded))


def _render_static_context(world: dict[str, Any]) -> str:
    """Render the fixed rulebook as terse text.

    This block is byte-identical for every agent and tick of a run, so it can sit at the
    start of the request as a stable, cacheable prefix. It carries the same information as
    the old JSON sections (valid_actions, mechanics, recipes, terrain_rules, reserve_scale)
    at roughly half the size.
    """

    reserve_max = world.get("reserve_scale", {}).get("maximum", {})
    lines: list[str] = []
    lines.extend(_prompt_rules(world))
    lines.append(objective_instruction(world))
    ledger_prompt_mode = str(world.get("town_ledger_prompt_mode", "baseline"))
    ledger_output_mode = str(world.get("town_ledger_output_mode", "action"))
    ledger_submission = (
        'add {"mode":"ledger","text":"Short title\\nConcrete body","to":""} to messages'
        if ledger_output_mode == "message"
        else 'add {"type":"post_ledger_note","title":"Short title","body":"Concrete body"} to actions'
    )
    if ledger_output_mode == "disabled":
        ledger_prompt_mode = "disabled"
    if ledger_prompt_mode == "baseline":
        if world.get("economy_mode") == "organic":
            lines.append(
                'LEDGER RULE: the town ledger is durable and world-global; distant agents cannot see local facts. '
                "When a useful specialty/resource/supply/need/offer fact is absent from recent notes, "
                f"{ledger_submission}; do not repeat unchanged facts."
            )
        ledger_prompt_mode = "legacy"
    if world.get("economy_mode") == "organic" and ledger_prompt_mode in {
        "salient",
        "mandated",
        "bootstrap_one",
        "reflect",
        "private_value",
        "decision_rule",
        "perspective",
    }:
        lines.append(
            "The town ledger is the only durable world-global communication channel. "
            "Every living agent can read its recent notes from anywhere on later ticks. "
            f"To post, {ledger_submission}. Use it for information that should outlive recent events or "
            "reach agents beyond local speech and broadcast range; use free-form messages "
            "for immediate local conversation."
        )
    if world.get("economy_mode") == "organic" and ledger_prompt_mode == "mandated":
        lines.append(
            f"Capability check: on tick 0, {ledger_submission} to state your specialty "
            "or intended role and one useful resource fact."
        )
    if world.get("economy_mode") == "organic" and ledger_prompt_mode == "bootstrap_one":
        lines.append(
            f"One-time institutional bootstrap: only if self.id is agent-1 and tick is 0, "
            f"{ledger_submission} with your specialty and one concrete local resource fact. "
            "All other posting remains your choice."
        )
    if world.get("economy_mode") == "organic" and ledger_prompt_mode == "reflect":
        lines.append(
            "Decision audit: begin intent with LEDGER POST or LEDGER SKIP and briefly state "
            "whether you currently have novel information whose value to nonlocal agents "
            "justifies a durable update. Posting remains your choice."
        )
    if world.get("economy_mode") == "organic" and ledger_prompt_mode == "private_value":
        lines.append(
            "Distant complementary agents cannot discover your specialty, supplies, or needs "
            "through local speech. Durable discovery can bring you trade, materials, and aid, "
            "so treat a concise ledger update as part of your own long-term resilience when it is novel."
        )
    if world.get("economy_mode") == "organic" and ledger_prompt_mode == "decision_rule":
        lines.append(
            "Ledger decision rule: when your specialty, a concrete resource location, a current supply, "
            "an unmet need, or an offer is useful beyond your local area and is not already represented "
            f"in recent notes, {ledger_submission}. Do not repeat unchanged information."
        )
    if world.get("economy_mode") == "organic" and ledger_prompt_mode == "perspective":
        lines.append(
            "Information perspective: agents beyond local range cannot see your specialty, local map, "
            "inventory, nearby speech, or private observations. A fact familiar to you may still be new "
            "to the town; judge public novelty by whether the concrete fact is already represented in "
            "recent ledger notes, not by whether you personally already know it."
        )
    lines.append("")
    lines.append(
        f"WORLD: {world.get('width', '?')}x{world.get('height', '?')} grid, visible radius {world.get('visible_radius', '?')}, "
        f"{world.get('action_points_per_tick', '?')} action points per tick."
    )
    lines.append(
        "RESERVES (min 0, higher is better): "
        + ", ".join(f"{name} max {value}" for name, value in sorted(reserve_max.items()))
    )
    lines.append(
        "DYNAMIC KEYS: map p=[x,y],t=terrain,r=resources,c=claim,a=access; "
        "nearby p=[x,y],hp=health,d=distance,carry/condition are visible summaries."
    )
    lines.append("")
    lines.append("TERRAIN (move_cost/max_occupants):")
    for name, rule in sorted(TERRAIN_RULES.items()):
        passable = "" if rule.passable else ", impassable"
        lines.append(f"- {name}: {rule.move_cost}/{rule.max_occupants}{passable}")
    if world.get("world_variant") == "frontier":
        length = world.get("season_length_ticks", 12)
        winter_damage = world.get("winter_exposure_damage", 3)
        storm_damage = world.get("storm_exposure_damage", 4)
        lines.append("")
        lines.append(f"SEASONS (cycle {'->'.join(SEASON_ORDER)}, {length} ticks each; current season is in your observation):")
        if world.get("hidden_world_mode", "off") in PLAIN_SEASON_MODES:
            if world.get("investment_mode", "off") in FOLDED_INVESTMENT_MODES:
                lines.extend(DORMANT_WINTER_SEASON_LINES)
            else:
                lines.extend(PLAIN_SEASON_LINES)
        else:
            for name in SEASON_ORDER:
                factors = SEASONS[name]
                storm_text = f", storms possible" if factors["storms"] > 0 else ""
                lines.append(
                    f"- {name}: wild regrowth x{factors['regen']}, farm work/growth x{factors['farm']}{storm_text}"
                )
        if world.get("hidden_world_mode", "off") in SOIL_MODES:
            lines.append(FARMLAND_LINE)
        lines.append(
            f"- exposure: each winter tick costs {winter_damage} health, and each storm tick {storm_damage} more, unless you end the tick on a completed shelter or house tile."
        )
        lines.append(
            "- storms strike only in autumn/winter; a storm_warning in your observation means a storm hits next tick."
        )
        hidden_mode = world.get("hidden_world_mode", "off")
        if hidden_mode in HIDDEN_FACT_HINT_MODES:
            lines.append(
                "- this world's land is not fully described here: crop suitability varies by area, and regrowth "
                "and winter severity vary by world. Learn them from what you observe."
            )
        if hidden_mode in SHOCK_MODES:
            lines.append(
                "- droughts, blights, and cold snaps can strike without warning and cut regrowth or farm output; "
                "an active one appears as shock in your season observation."
            )
        lines.append(
            "- road (structure): moving onto a tile with a completed road costs 1 ap/en regardless of terrain; roads are usable by everyone."
        )
        if world.get("investment_mode", "off") in FOLDED_INVESTMENT_MODES:
            lines.append(
                "- irrigation (structure): built on a tile with a completed farm plot; increases farm yield, and irrigated farms hold up better in droughts."
            )
        else:
            lines.append(
                "- irrigation (structure): built on a tile with a completed farm plot; increases farm yield and keeps the farm working at half rate through winter."
            )
        if world.get("investment_mode", "off") in INVESTMENT_SECTION_MODES:
            lines.extend(INVESTMENT_RULE_LINES)
    lines.append("")
    lines.append("ACTIONS (cost ap/en; omitted en=0):")
    disabled_actions = set(world.get("disabled_actions", []))
    world_recipes = world.get("recipes", {})
    recipe_names = list(world_recipes)
    structure_names = [
        name for name, recipe in world_recipes.items() if not recipe.get("outputs")
    ]
    schema = action_schema_for_transfers(world.get("transfer_kind_mode", "self_declared"))
    if world.get("standing_orders"):
        schema = [markets.with_lots(a) for a in schema] + list(markets.actions(world["supply_commitments"]))
    for action in schema:
        if ledger_output_mode == "disabled" and action.get("type") == "post_ledger_note":
            continue
        if action.get("type") in disabled_actions:
            continue
        if world.get("economy_mode") != "organic" and action.get("type") in ORGANIC_ONLY_ACTION_TYPES:
            continue
        cost = action.get("cost", {})
        params = action.get("parameters", {})
        if recipe_names and action.get("type") == "craft" and "recipe" in params:
            params = {**params, "recipe": recipe_names}
        if world.get("investment_mode", "off") != "off":
            if action.get("type") == "consume":
                params = {**params, "item": "food|water|preserved_food"}
            elif action.get("type") == "equip":
                params = {**params, "item": "tool|advanced_tool|clothing"}
        if structure_names and action.get("type") == "build" and "structure" in params:
            params = {**params, "structure": structure_names}
        param_text = (
            " {" + ",".join(f"{key}={_compact_parameter(value)}" for key, value in params.items()) + "}"
            if params
            else ""
        )
        action_type = str(action["type"])
        action_points = cost.get("action_points", 0)
        if action_type in COMMUNICATION_ACTION_TYPES:
            action_points = world.get("communication_action_cost", action_points)
        elif action_type == "post_ledger_note":
            action_points = world.get("town_ledger_action_cost", action_points)
        elif action_type in GROUP_ADMIN_ACTION_TYPES:
            action_points = world.get("group_admin_action_cost", action_points)
        energy = cost.get("energy", 0)
        cost_text = f"{action_points}ap" + (f",{energy}en" if energy else "")
        effect = cost.get("effect")
        effect_text = f" ({effect})" if effect else ""
        lines.append(f"- {action['type']}{param_text} cost:{cost_text}{effect_text}")
    lines.append("")
    lines.append("RECIPES (inputs -> cost, terrain):")
    for name, recipe in sorted(world.get("recipes", {}).items()):
        inputs = "+".join(f"{qty} {item}" for item, qty in sorted(recipe.get("inputs", {}).items()))
        outputs = recipe.get("outputs", {})
        output_text = " -> " + "+".join(f"{qty} {item}" for item, qty in sorted(outputs.items())) if outputs else ""
        terrain_values = recipe.get("required_terrain", [])
        terrain = f", terrain: {'|'.join(terrain_values)}" if terrain_values else ""
        structure_name = recipe.get("required_structure")
        structure = f", at: {structure_name}" if structure_name else ""
        lines.append(
            f"- {name}: {inputs}{output_text} -> {recipe.get('action_points')}ap,{recipe.get('energy')}en{terrain}{structure}"
        )
    if world.get("practice_returns"):
        lines.extend([
            "",
            "WORK:",
            "- Gathering food trains foraging. Water and fiber train water_collection and fiber_gathering separately.",
            "- Successful work builds skill. Later gains take more practice except for water.",
            f"- Equipped tool lasts {PRACTICE_TOOL_LIFE['tool']} uses, advanced_tool {PRACTICE_TOOL_LIFE['advanced_tool']}. At skill yield bonus +2 or higher, either adds one extra unit before limits.",
            "- At crafting skill 4+, workshop crafting costs 1 AP less than listed (minimum 1).",
        ])
    if world.get("productive_sites"):
        lines.append("- Local site_bonus adds 1 to listed extraction yields within stock and bag limits, or 3 to farm work before seasonal scaling.")
    if world.get("concentrated_materials"):
        lines.append("- Local material_regrowth multiplies regrowth of forest wood, mountain stone and ore, and plains fiber.")
    if world.get("recurring_inputs"):
        lines.append("- Owners and contributors can maintain_structure. Each bill consumes one unit. upkeep_cycle lists repeating inputs, current first. A missed bill stays due.")
        lines.append("- Maintenance cycles: " + ", ".join(
            name + " " + "/".join(cycle) for name, cycle in UPKEEP_CYCLES.items()
            if name in world.get("recipes", {})
        ))
    if world.get("standing_orders"):
        lines.extend(markets.instructions(world))
    stalls = world.get("trade_settlement") == "local_stall"
    physical = stalls or world.get("trade_settlement") == "physical_meeting_at_escrow_position"
    if physical:
        lines.extend(
            [
                "",
                "PHYSICAL EXCHANGE (offer_trade):" if world.get("standing_orders") else "PHYSICAL EXCHANGE:",
                *([
                    "- Offer give-items are deposited here for all lots. The seller may leave.",
                    "- accept_trade buys one lot at escrow_position. Bring receive and make room for give after payment.",
                    "- If away or overloaded, collect payments_to_collect at the stall via pick_up with pile_id (seller only while alive).",
                ] if stalls else [
                    "- Offer give-items are deposited at escrow_position; both parties must meet there to settle.",
                ]),
                (f"- Public offers reach at least radius {world['trade_notice_radius']}. Prices paid remain local."
                 if world.get("trade_notice_radius") else
                 "- Public offers/prices are local knowledge; agents must move information."),
                "- Expired/rejected goods remain as an owned pile if the owner is away.",
                *([] if world.get("practice_returns") and world.get("specialization_mode") == "generalists" else [
                    "- High-aptitude specialty work yields more for less energy; low aptitude costs +2 energy and learns slowly.",
                ]),
                "- ingot, advanced_tool, mint_coin require crafting skill 4 and a workshop.",
            ]
        )
        lines.extend(
            [
                "",
                "DELIVERY CONTRACTS:",
                *(["- deliver_contract requires both parties on the same tile. Acceptance escrows payment without a meeting.",
                   "- Remote default leaves forfeited collateral for buyer pick_up at the proposer location (payments_to_collect)."]
                  if world.get("physical_contracts") else []),
                *(["- Discover and accept proposals within visible radius of posted_at, the original posting tile. Parties retain accepted terms anywhere."]
                  if world.get("local_contracts") else
                  ["- Open proposals can be discovered and accepted anywhere."] if world.get("physical_contracts") else []),
                "- propose_contract names an agent or open counterparty, give/payment bundles, an absolute deadline 1-20 ticks ahead, and optional proposer collateral; proposal moves nothing.",
                "- accept_contract escrows the buyer's full payment and the proposer's collateral; deliver_contract settles one full delivery; missed deadlines return payment and forfeit collateral.",
                "- each agent may have at most 3 unaccepted proposals and 5 active contracts as either party; unaccepted proposals expire after 5 ticks and may be cancelled by the proposer.",
            ]
        )
        if ledger_output_mode != "disabled" and world.get("town_ledger_prompt_mode", "baseline") != "baseline":
            lines.extend(
                [
                    "",
                    "TOWN LEDGER:",
                    "- post_ledger_note appends a public world-global note (title <=60 chars, body <=400); each agent may post once per tick.",
                    "- the latest 8 notes and total note count are in town_ledger. Notes can share prices, agreements, laws, or other durable public information.",
                ]
            )
    lines.append("")
    folded = world.get("investment_mode", "off") in FOLDED_INVESTMENT_MODES
    for section_name, notes in COMPACT_MECHANICS.items():
        lines.append(f"{section_name}:")
        if folded:
            notes = tuple(INVESTMENT_NOTE_OVERRIDES.get(text, text) for text in notes)
            notes += INVESTMENT_EXTRA_NOTES.get(section_name, ())
        for text in notes:
            if physical and text.startswith(
                "offer_contract:"
            ):
                continue
            if physical and text.startswith(
                "offer_trade:"
            ):
                text = "offer_trade: deposit goods here; recipient initially visible or public local; "
                text += "buyer visits to settle" if stalls else "meet here to settle"
            lines.append(f"- {text}")
    return "\n".join(lines)


def _compact_parameter(value: Any) -> str:
    if isinstance(value, list):
        return "|".join(str(item) for item in value)
    text = str(value)
    replacements = {
        " optional": "?",
        "string": "str",
        "item counts per lot": "{item:n}/lot",
        "item counts": "{item:n}",
        "agent_id list": "[agent_id]",
    }
    for source, replacement in replacements.items():
        text = text.replace(source, replacement)
    return text


def build_dynamic_observation(observation: dict[str, Any]) -> dict[str, Any]:
    """Strip the static rulebook and default-valued noise from a full observation.

    Everything informative about the current state stays; fields that are empty, false,
    derivable from the static context (tile passable/move_cost), or internal to the engine
    (event scope/recipients/data) are omitted.
    """

    if observation.get("world", {}).get("world_revision") == "frontier-v6":
        from agent_world.world_revisions.frontier_v6.interface import build_dynamic_observation as historical
        return historical(observation)

    dynamic = {
        key: value
        for key, value in observation.items()
        if key not in ("valid_actions", "action_format", "world", "visible_agents")
    }
    dynamic["tick"] = observation.get("tick", 0)
    dynamic["local_map"] = [_slim_tile(tile) for tile in observation.get("local_map", [])]
    dynamic["self"] = _slim_self(observation.get("self", {}))
    dynamic["nearby_agents"] = [
        _slim_nearby_agent(agent) for agent in observation.get("nearby_agents", [])
    ]
    feedback = list(observation.get("recent_action_feedback", []))
    own_id = observation.get("self", {}).get("id")
    dynamic["recent_events"] = [
        _slim_event(event)
        for event in observation.get("recent_events", [])[-12:]
        if not (
            event.get("type") in ACTION_FAILURE_EVENT_TYPES
            and event.get("actor_id") == own_id
            and feedback
        )
    ]
    dynamic["recent_action_feedback"] = [_slim_feedback(item) for item in feedback]
    dynamic["memory"] = list(observation.get("memory", []))[-16:]
    dynamic["market_history"] = [
        _slim_market_transaction(item) for item in observation.get("market_history", [])[-12:]
    ]
    return {key: value for key, value in dynamic.items() if value not in ([], {}, None)}


def _slim_market_transaction(item: dict[str, Any]) -> dict[str, Any]:
    keys = (
        "tick",
        "trade_id",
        "market_id",
        "side",
        "lots",
        "commitment_id",
        "contract_id",
        "seller_id",
        "buyer_id",
        "give",
        "receive",
        "position",
    )
    return {key: item[key] for key in keys if item.get(key) not in (None, {}, [])}


def _slim_tile(tile: dict[str, Any]) -> dict[str, Any]:
    slim: dict[str, Any] = {
        "p": [tile["x"], tile["y"]],
        "t": tile["terrain"],
    }
    resources = {item: qty for item, qty in tile.get("resources", {}).items() if qty}
    if resources:
        slim["r"] = resources
    if "material_regrowth" in tile:
        slim["material_regrowth"] = tile["material_regrowth"]
    if tile.get("site_bonus"):
        slim["site_bonus"] = tile["site_bonus"]
    if tile.get("claimed_by"):
        slim["c"] = tile["claimed_by"]
        slim["a"] = bool(tile.get("access_granted"))
    # Nearby agents already have one canonical summary with position below;
    # repeating their full public summary inside the tile is pure duplication.
    for key in ("item_piles", "structures"):
        if tile.get(key):
            slim[key] = tile[key]
    return slim


def _slim_self(agent: dict[str, Any]) -> dict[str, Any]:
    omit_when_default = {
        "alive": True,
        "reputation": 0,
    }
    slim: dict[str, Any] = {}
    for key, value in agent.items():
        if key == "name":
            continue
        if key in omit_when_default and value == omit_when_default[key]:
            continue
        if value in ([], {}, None):
            continue
        slim[key] = value
    return slim


def _slim_nearby_agent(agent: dict[str, Any]) -> dict[str, Any]:
    slim: dict[str, Any] = {
        "id": agent.get("id"),
        "p": [agent.get("position", {}).get("x"), agent.get("position", {}).get("y")],
        "hp": agent.get("health"),
        "d": agent.get("distance"),
    }
    if agent.get("reputation"):
        slim["rep"] = agent["reputation"]
    if agent.get("groups"):
        slim["groups"] = agent["groups"]
    if agent.get("visible_carry"):
        slim["carry"] = agent["visible_carry"]
    if agent.get("visible_condition"):
        slim["condition"] = agent["visible_condition"]
    return slim


def _slim_feedback(item: dict[str, Any]) -> dict[str, Any]:
    if item.get("failed_action"):
        return {"tick": item.get("tick"), "failed_action": item["failed_action"]}
    slim = {
        "tick": item.get("tick"),
        "error": item.get("reason"),
        "action": item.get("attempted_action"),
    }
    if item.get("format_note"):
        slim["note"] = item["format_note"]
    if item.get("contention_cause"):
        slim["cause"] = item["contention_cause"]
    return slim


def _slim_event(event: dict[str, Any]) -> dict[str, Any]:
    slim: dict[str, Any] = {"tick": event.get("tick"), "type": event.get("type")}
    if event.get("actor_id"):
        slim["actor"] = event["actor_id"]
    if event.get("message"):
        slim["message"] = event["message"]
    return slim


def build_agent_prompt(observation: dict[str, Any], compact: bool = False) -> str:
    """Build a neutral prompt that describes constraints, not objectives.

    ``compact=True`` produces the static-context + slim-dynamic form the LLM brain sends
    (rules as terse text, state as minimal JSON). The default form keeps the full
    observation as indented JSON for logs and inspection.
    """

    if compact:
        return "\n".join(
            [
                build_static_context(observation.get("world", {})),
                "",
                "The current observation follows as JSON:",
                json.dumps(build_dynamic_observation(observation), separators=(",", ":"), sort_keys=True),
            ]
        )
    return "\n".join(
        [
            *_prompt_rules(observation.get("world", {})),
            objective_instruction(observation.get("world", {})),
            "The observation follows as JSON:",
            json.dumps(observation, indent=2, sort_keys=True),
        ]
    )


def parse_agent_response(response: str | dict[str, Any] | AgentDecision) -> AgentDecision:
    """Parse a JSON LLM response into an AgentDecision.

    Invalid JSON becomes a wait decision with the failure captured as intent.
    The world engine will still validate every action in the parsed decision.
    """

    if isinstance(response, AgentDecision):
        return response
    if isinstance(response, str):
        try:
            value = json.loads(response)
        except json.JSONDecodeError as exc:
            salvaged = _extract_json_object(response)
            if salvaged is not None:
                return AgentDecision.from_json_like(salvaged)
            return AgentDecision(intent=f"Invalid JSON response: {exc}", actions=[{"type": "wait"}], failure_kind="model_output")
        return AgentDecision.from_json_like(value)
    return AgentDecision.from_json_like(response)


def _extract_json_object(text: str) -> dict[str, Any] | None:
    """Salvage the first balanced JSON object from noisy model output.

    Handles markdown code fences, prose before/after the JSON, and trailing garbage.
    Returns None when no parseable object exists (e.g. truncated output).
    """

    start = text.find("{")
    while start != -1:
        depth = 0
        in_string = False
        escaped = False
        for index in range(start, len(text)):
            char = text[index]
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    try:
                        value = json.loads(text[start : index + 1])
                    except json.JSONDecodeError:
                        break
                    return value if isinstance(value, dict) else None
        start = text.find("{", start + 1)
    return None


def _visible_positions(center: Position, radius: int, width: int, height: int) -> list[Position]:
    positions: list[Position] = []
    for y in range(max(0, center.y - radius), min(height, center.y + radius + 1)):
        for x in range(max(0, center.x - radius), min(width, center.x + radius + 1)):
            pos = Position(x, y)
            if center.distance_to(pos) <= radius:
                positions.append(pos)
    return positions


def _event_visible_to(event: Event, agent: Agent, radius: int, *, local_public: bool = False) -> bool:
    if event.scope == "public":
        if not local_public or event.position is None:
            return True
        audible_radius = radius
        if event.type == "broadcast":
            try:
                audible_radius = max(radius, int(event.data.get("radius", radius)))
            except (TypeError, ValueError):
                audible_radius = radius
        return agent.position.distance_to(event.position) <= audible_radius
    if event.actor_id == agent.id or agent.id in event.recipients:
        return True
    if event.scope == "private":
        return False
    return event.position is not None and agent.position.distance_to(event.position) <= radius


def _recent_visible_events(state: WorldState, agent: Agent, radius: int) -> list[dict[str, Any]]:
    """Return the newest visible events without global traffic crowding them out."""

    visible: list[dict[str, Any]] = []
    limit = state.config.recent_event_limit
    for event in chain(reversed(state.events), reversed(getattr(state, "prior_events", ()))):
        if event.type in AGENT_IO_EVENT_TYPES or event.type in HARNESS_CONTROL_EVENT_TYPES:
            continue
        if not _event_visible_to(
            event,
            agent,
            radius,
            local_public=state.config.economy_mode == "organic",
        ):
            continue
        if state.config.local_contracts and event.data.get("contract"):
            terms = event.data["contract"]
            if terms.get("counterparty") != "open" and agent.id not in (
                    terms.get("counterparty"), terms.get("proposer_id"), terms.get("buyer_id")):
                continue
        if state.config.standing_orders and agent.id != event.actor_id and agent.id not in event.recipients:
            trade = event.data.get("trade") or event.data.get("commitment") or {}
            contract = event.data.get("contract") or {}
            if (trade.get("to_agent", "any") != "any" or event.type == "gift"
                    or contract.get("counterparty", "open") != "open"):
                continue
            site = state.structures.get(trade.get("market_id"))
            if site and not _can_inspect_structure(agent, site):
                continue
        visible.append(event.to_dict())
        if len(visible) >= limit:
            break
    return list(reversed(visible))


def _can_inspect_structure(agent: Agent, structure: Any) -> bool:
    return (
        _controls_owner(agent, structure.owner_id)
        or _has_access_grant(agent, structure.access)
        or bool(getattr(structure, "public_access", False))
    )


def _trade_listing(state: WorldState, agent: Agent, trade: Any) -> dict[str, Any]:
    listing = trade.summary()
    if trade.side:
        listing.update(markets.order_record(trade))
    if (state.config.local_stalls or trade.side) and agent.id != trade.from_agent:
        listing["distance_to_stall"] = agent.position.distance_to(trade.escrow_position)
        listing["missing_payment"] = dict(Counter(trade.receive) - agent.inventory)
        weight = agent.exchange_weight(trade.receive, trade.give)
        listing["extra_space_needed"] = max(0, weight - agent.carry_capacity)
    return listing


def _trade_visible_to_agent(state: WorldState, agent: Agent, trade: Any, radius: int) -> bool:
    if trade.from_agent == agent.id or trade.to_agent == agent.id:
        return True
    if trade.to_agent != "any":
        return False
    if getattr(trade, "market_scope", "local") == "global":
        return True
    if trade.side:
        if trade.market_id:
            site = state.structures[trade.market_id]
            if not site.active or not _can_inspect_structure(agent, site):
                return False
        return agent.position.distance_to(trade.escrow_position) <= markets.notice_radius(state, trade)
    offerer = state.agents.get(trade.from_agent)
    location = getattr(trade, "escrow_position", None) or (offerer.position if offerer is not None else None)
    return location is not None and agent.position.distance_to(location) <= max(radius, state.config.trade_notice_radius)


def _visible_market_history(state: WorldState, agent: Agent, radius: int) -> list[dict[str, Any]]:
    history = list(getattr(state, "market_history", []))
    if state.config.economy_mode != "organic":
        return history
    visible: list[dict[str, Any]] = []
    for transaction in history:
        if agent.id in {transaction.get("seller_id"), transaction.get("buyer_id")}:
            visible.append(transaction)
            continue
        if state.config.standing_orders or state.config.local_contracts:
            trade = state.trades.get(transaction.get("trade_id"))
            if trade and trade.to_agent != "any":
                continue
            contract = state.contracts.get(transaction.get("contract_id"))
            if contract and contract.counterparty_id != "open":
                continue
            site = state.structures.get(transaction.get("market_id"))
            if site and not _can_inspect_structure(agent, site):
                continue
        position = transaction.get("position")
        if not isinstance(position, dict):
            continue
        try:
            trade_position = Position(int(position["x"]), int(position["y"]))
        except (KeyError, TypeError, ValueError):
            continue
        if agent.position.distance_to(trade_position) <= radius:
            visible.append(transaction)
    return visible


def _has_access_grant(agent: Agent, access: set[str]) -> bool:
    return agent.id in access or bool(agent.groups.intersection(access))


def _controls_owner(agent: Agent, owner_id: str | None) -> bool:
    return owner_id == agent.id or (owner_id is not None and owner_id in agent.groups)


def _recent_action_feedback(
    state: WorldState, agent: Agent, *, causal: bool = False
) -> list[dict[str, Any]]:
    feedback = []
    current = event_index(state).feedback[agent.id]
    for event in chain(reversed(current), reversed(getattr(state, "prior_events", ()))):
        if event.actor_id != agent.id or event.type not in ACTION_FAILURE_EVENT_TYPES:
            continue
        action = event.data.get("action", {})
        item = {
            "tick": event.tick,
            "reason": event.message,
            "attempted_action": action,
        }
        if causal and event.type == "contention_failure":
            item["contention_cause"] = _contention_feedback_message(
                str(event.data.get("contention_cause") or "")
            )
        if isinstance(action, dict) and isinstance(action.get("fields"), dict):
            item["format_note"] = (
                "Do not put arguments inside fields. Move each field to the top level, "
                "for example {\"type\":\"move\",\"direction\":\"east\"}."
            )
        feedback.append(item)
        if len(feedback) >= 5:
            break
    return list(reversed(feedback))


def _contention_feedback_message(cause: str) -> str:
    messages = {
        "resource_taken_earlier_this_tick": (
            "Another agent obtained the remaining resource before this action resolved."
        ),
        "destination_filled_earlier_this_tick": (
            "Another agent occupied the destination before this action resolved."
        ),
        "item_taken_earlier_this_tick": (
            "Another agent took the item before this action resolved."
        ),
        "trade_resolved_earlier_this_tick": (
            "Another agent resolved the trade before this action resolved."
        ),
        "tile_claimed_earlier_this_tick": (
            "Another agent claimed the tile before this action resolved."
        ),
        "structure_started_earlier_this_tick": (
            "Another agent started construction here before this action resolved."
        ),
    }
    return messages.get(
        cause,
        "Another agent changed the relevant shared state before this action resolved.",
    )


def _minimal_action_feedback(state: WorldState, agent: Agent) -> list[dict[str, Any]]:
    """Name only action types that failed in the immediately preceding tick."""

    previous_tick = state.tick - 1
    feedback: list[dict[str, Any]] = []
    for event in state.events:
        if (
            event.tick != previous_tick
            or event.actor_id != agent.id
            or event.type not in ACTION_FAILURE_EVENT_TYPES
        ):
            continue
        action = event.data.get("action")
        action_type = action.get("type") if isinstance(action, dict) else None
        feedback.append(
            {"tick": event.tick, "failed_action": str(action_type or "unknown")}
        )
    return feedback[-5:]


class PreparedObservation(dict):
    """A fresh per-decision observation with reusable transport bytes."""
    def __init__(self, observation):
        super().__init__(observation)
        self.dynamic_json = json.dumps(build_dynamic_observation(self), separators=(",", ":"), sort_keys=True)


def dynamic_observation_json(observation: dict[str, Any]) -> str:
    if isinstance(observation, PreparedObservation):
        return observation.dynamic_json
    return json.dumps(build_dynamic_observation(observation), separators=(",", ":"), sort_keys=True)
