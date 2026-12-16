"""Agent brain interfaces and deterministic non-LLM brains for testing."""

from __future__ import annotations

from typing import Any, Protocol

from agent_world.models import AgentDecision
from agent_world.rules import CONSUMABLE_EFFECTS, DIRECTIONS, RESOURCE_WEIGHTS, TERRAIN_RULES, WORK_ACTIONS


class AgentBrain(Protocol):
    def decide(self, observation: dict[str, Any]) -> AgentDecision:
        """Return an AgentDecision for a single tick."""


class NullBrain:
    def decide(self, observation: dict[str, Any]) -> AgentDecision:
        return AgentDecision(intent="Wait and observe.", actions=[{"type": "wait"}])


class SurvivalBrain:
    """Small deterministic brain used for testing rails, not for emergence claims."""

    def decide(self, observation: dict[str, Any]) -> AgentDecision:
        agent = observation["self"]
        reserves = agent["reserves"]
        inventory = agent["inventory"]
        limits = observation["world"]["reserve_scale"]["maximum"]
        actions: list[dict[str, Any]] = [
            {"type": "consume", "item": item}
            for item in ("food", "water")
            if inventory.get(item) and reserves[item] + CONSUMABLE_EFFECTS[item][item] <= limits[item]
        ]
        budget = observation["world"]["action_points_per_tick"]
        if len(actions) < budget:
            actions.append(_forage(observation, budget - len(actions)))
        return AgentDecision(intent="Find food and water and rest between trips.", actions=actions[:budget])


def _forage(observation: dict[str, Any], budget: int) -> dict[str, str]:
    agent = observation["self"]
    energy = agent["reserves"]["energy"]
    room = agent["carry_capacity"] - agent["carry_weight"]
    position = agent["position"]
    x, y = position["x"], position["y"]
    tiles = observation["local_map"]
    neighbors = {(t["x"] - x, t["y"] - y): t for t in tiles}
    wait = {"type": "wait"}
    # Carry at most two of each supply and seek the lower reserve first.
    for item in sorted(("water", "food"), key=lambda k: agent["reserves"][k]):
        if agent["inventory"].get(item, 0) >= 2 or room < RESOURCE_WEIGHTS[item]:
            continue
        sources = [(dx, dy) for (dx, dy), tile in neighbors.items()
                   if tile["resources"].get(item, 0) and (tile["passable"] or item == "water")]
        if not sources:
            continue
        distance = min(abs(dx) + abs(dy) for dx, dy in sources)
        adjacent_water = item == "water" and any(
            step in sources and neighbors[step]["terrain"] == "water" for step in DIRECTIONS
        )
        if distance == 0 or adjacent_water:
            if energy < int(WORK_ACTIONS["gather"]["energy"]):
                return wait
            return {"type": "gather", "resource": item}
        for direction, (dx, dy) in DIRECTIONS.items():
            tile = neighbors.get((dx, dy))
            if not tile or not tile["passable"] or tile["move_cost"] > min(energy, budget):
                continue
            if len(tile["agents"]) >= TERRAIN_RULES[tile["terrain"]].max_occupants:
                continue
            if any(abs(tx - dx) + abs(ty - dy) < distance for tx, ty in sources):
                return {"type": "move", "direction": direction}
    return wait
