"""
Scenario definitions for the El Niño impact model.

Three scenarios are modeled: Moderate (~35%), Strong (~30%), Super/Record (~33%).
No "Mild" scenario — current NOAA/WMO/IRI forecasts (June 2026) rule it out.
"""

from dataclasses import dataclass


@dataclass
class Scenario:
    """Scenario definition with ONI ranges and assumptions."""

    name: str
    oni_peak_min: float
    oni_peak_max: float
    probability: float
    description: str

    # TODO: Add other scenario parameters as modeling choices solidify
    # - Draft restriction assumptions
    # - Transit cap assumptions
    # - Economic elasticity multipliers


# Defined scenarios
MODERATE = Scenario(
    name="Moderate",
    oni_peak_min=1.0,
    oni_peak_max=1.5,
    probability=0.35,
    description="Moderate El Niño",
)

STRONG = Scenario(
    name="Strong",
    oni_peak_min=1.5,
    oni_peak_max=2.0,
    probability=0.30,
    description="Strong El Niño",
)

SUPER = Scenario(
    name="Super",
    oni_peak_min=2.0,
    oni_peak_max=3.0,
    probability=0.33,
    description="Super/Record El Niño",
)

ALL_SCENARIOS = [MODERATE, STRONG, SUPER]
