"""Two diagnostic continuations of a trusted, completed local v9 world."""
from hashlib import sha256
from pathlib import Path

from agent_world.brain_factory import PopulationSpec
from agent_world.interface import AGENT_IO_EVENT_TYPES, HARNESS_CONTROL_EVENT_TYPES
from agent_world.persistence import load_run_checkpoint
from agent_world.world import WorldEngine

PARENT = "gpt-6-3-astra-v9-20261219"
CHECKPOINT = "2884769176130b3ddf8b47d41e421295744dcf5d02c0c50ccc8c977c497cdb67"
PLOT = "structure-5"


class SpringFailure(WorldEngine):
    """A local crop loss, leaving stored goods and movement intact."""

    def _action_farm(self, agent, action, action_points):
        if self.state.tick < 90 and agent.position == self.state.structures[PLOT].position:
            self._invalid(agent, action, "Crop failure prevents farming here this spring.")
            return action_points - 2
        return super()._action_farm(agent, action, action_points)

    def _regenerate_resources(self):
        super()._regenerate_resources()
        # Regeneration precedes the tick increment. Allow growth entering summer.
        if self.state.tick < 89:
            self.state.tile_at(self.state.structures[PLOT].position).resources["food"] = 0


def branch(path: Path, condition, config, population):
    if condition not in ("ordinary", "crop-loss"):
        raise ValueError("Unknown spring treatment")
    if sha256(path.read_bytes()).hexdigest() != CHECKPOINT:
        raise ValueError("Spring experiment requires the original trusted checkpoint")
    engine, extra = load_run_checkpoint(path)
    saved = PopulationSpec.from_dict(extra["run"]["population"])
    expected = population.bind_assignments(engine, strategy="ordered", seed=0)
    if engine.state.config != config or saved.to_dict(engine.state.agents) != expected.to_dict(engine.state.agents):
        raise ValueError("World or population differs from the parent")
    # Preserve what agents can see without billing or counting parent decisions.
    state = engine.state
    state.prior_events = tuple(e for e in state.events
                               if e.type not in AGENT_IO_EVENT_TYPES | HARNESS_CONTROL_EVENT_TYPES)
    state.events = []
    engine._session_quota_state = {}
    engine.branch_origin = dict(parent=PARENT, seed=41, tick=state.tick,
                                checkpoint_sha256=CHECKPOINT, condition=condition)
    if condition == "crop-loss":
        treatment = SpringFailure.__new__(SpringFailure)
        treatment.__dict__.update(vars(engine))
        engine = treatment
        plot = state.structures[PLOT]
        tile = state.tile_at(plot.position)
        lost = tile.resources["food"]
        tile.resources["food"] = 0
        engine.log_event("crop_failure", position=plot.position, scope="local",
                         message="This plot's food crop failed for spring. Growth resumes in summer.",
                         data={"structure_id": PLOT, "food_lost": lost, "until_tick": 90})
    return engine, saved, {"brain_states": extra["brain_states"]}
