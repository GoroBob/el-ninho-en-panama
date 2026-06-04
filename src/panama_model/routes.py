"""
Route definitions and baseline parameters for global maritime shipping.

Four primary routes modeled:
1. Asia–US East Coast
2. US East Coast–Asia
3. Brazil East Coast–Asia
4. Europe–US West Coast
"""

from dataclasses import dataclass


@dataclass
class Route:
    """Route definition with baseline parameters."""

    name: str
    baseline_transit_days: float  # Via Panama Canal
    alternative_route_penalty_days: float  # Added days if rerouted
    baseline_annual_transits: int  # Approximate annual traffic

    # TODO: Refine all values from Panama Canal Authority and shipping data
    # TODO: Add vessel mix by class for each route


# Route definitions with placeholder values
ASIA_US_EAST = Route(
    name="Asia–US East Coast",
    baseline_transit_days=28.0,
    alternative_route_penalty_days=12.0,
    baseline_annual_transits=2500,
)

US_EAST_ASIA = Route(
    name="US East Coast–Asia",
    baseline_transit_days=28.0,
    alternative_route_penalty_days=12.0,
    baseline_annual_transits=2300,
)

BRAZIL_EAST_ASIA = Route(
    name="Brazil East Coast–Asia",
    baseline_transit_days=32.0,
    alternative_route_penalty_days=16.0,
    baseline_annual_transits=1200,
)

EUROPE_US_WEST = Route(
    name="Europe–US West Coast",
    baseline_transit_days=26.0,
    alternative_route_penalty_days=10.0,
    baseline_annual_transits=1800,
)

ALL_ROUTES = [ASIA_US_EAST, US_EAST_ASIA, BRAZIL_EAST_ASIA, EUROPE_US_WEST]
