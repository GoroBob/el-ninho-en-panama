"""
Layer 3: Capacity to Rerouting Decision

Per-vessel-class threshold decision rules: if available transits fall
below a threshold, vessels of that class are rerouted. Deterministic
rules capture operator behavior during constraints.

Input: Daily transit capacity by vessel class
Output: Boolean rerouting flags by vessel class
"""

# TODO: Implement decision rules
# - Define thresholds per vessel class (Panamax, Post-Panamax, Suezmax, etc.)
# - Decide: threshold as absolute number or fraction of baseline?
# - Document behavioral assumptions (e.g., risk aversion, backlog tolerance)
# - Validate against 2024 event (when did operators start rerouting?)


def compute_rerouting_flags(daily_transits_by_class: dict[str, int]) -> dict[str, bool]:
    """
    Determine rerouting for each vessel class based on capacity.

    Args:
        daily_transits_by_class: Dict of vessel class → daily transits

    Returns:
        Dict of vessel class → bool (True = reroute, False = use Canal)

    Raises:
        NotImplementedError: Placeholder function not yet implemented
    """
    raise NotImplementedError(
        "Layer 3 (Capacity to Rerouting) not yet implemented. "
        "Awaiting threshold definitions and behavioral assumptions."
    )
