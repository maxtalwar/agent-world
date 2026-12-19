"""Read-only interpretation of run evidence shared by the CLI and dashboard."""

TERMINAL_STATES = frozenset({"completed", "failed", "stopped", "invalid", "cancelled"})
RESTART_SCHEDULED = "restart_scheduled"
ACTIVE_CELLS = frozenset({
    "running", "waiting_quota", "launching", RESTART_SCHEDULED,
    "resume_scheduled",  # Older jobs.
    "stalled_process_reaped",
})


def operational_state(state, *, controller_state, attention, stop_reason, explicit_stop=False):
    """Overlay controller intent without confusing an idle process with a finished run."""
    if state == "completed":
        return state
    if explicit_stop and attention and attention != "quota_wait_budget_exhausted":
        return "needs_attention"
    if state not in TERMINAL_STATES and controller_state in {"waiting_quota", RESTART_SCHEDULED, "paused_by_operator"}:
        return controller_state
    if state != "running" and (stop_reason in {"insufficient_quota", "quota_exhausted"}
                               or attention == "quota_wait_budget_exhausted"):
        return "waiting_quota"
    return state
