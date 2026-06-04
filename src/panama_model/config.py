"""
Global configuration, constants, and baseline dates for the model.
"""

# Baseline dates
BASELINE_Q1_2026 = "2026-Q1"  # For incremental freight rate comparison
BASELINE_Q1_2024 = "2024-Q1"  # For historical-normal freight rate baseline

# Forecast period
FORECAST_START = "2026-Q3"
FORECAST_END = "2028-Q2"

# Scenarios
# TODO: Refine ONI ranges based on NOAA/WMO/IRI June 2026 forecasts
SCENARIOS = {
    "Moderate": {
        "oni_peak_range": (1.0, 1.5),
        "probability": 0.35,
        "description": "Moderate El Niño",
    },
    "Strong": {
        "oni_peak_range": (1.5, 2.0),
        "probability": 0.30,
        "description": "Strong El Niño",
    },
    "Super": {
        "oni_peak_range": (2.0, 3.0),
        "probability": 0.33,
        "description": "Super/Record El Niño",
    },
}

# Routes
# TODO: Refine baseline transit days and alternative-route penalties from Canal Authority data
ROUTES = [
    "Asia–US East Coast",
    "US East Coast–Asia",
    "Brazil East Coast–Asia",
    "Europe–US West Coast",
]

# Constraints
LINE_LENGTH = 100
