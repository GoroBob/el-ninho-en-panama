"""
Layer 1: ENSO -> Gatún Lake level.

.. deprecated:: task-4
   **DEPRECATED — superseded by the regime-based scenario engine**
   (``panama_model.scenarios.dry_season`` + ``layers.regimes`` + ``layers.trajectory``).
   This single-line monthly-anomaly model materially understates the tails (one
   trajectory per scenario; no crash regime, no bimodality, no compound two-year
   risk). **Kept for reference only** until the article ships — do not use it for
   forecasts. See ``docs/findings/layer1_v2_scenarios.md``.

Translates the Oceanic Niño Index (ONI) into a Gatún Lake water-level anomaly
using a lagged linear regression. El Niño (warm ENSO, high ONI) suppresses
rainfall over the Panama Canal watershed, drawing the lake down a few months
later — a negative, lagged relationship.

Modeling approach (kept deliberately simple, per project principles):

    lake_anomaly_m(t) = intercept + slope * ONI(t - lag_months)

where ``lake_anomaly_m`` is the lake level in meters relative to the 1991–2020
monthly climatology (the seasonal baseline). Absolute level is recovered by
adding the climatology back.

The regression is fit on the **official ACP daily Gatún history (1965–present)**
aggregated to monthly anomalies (727 months over many ENSO cycles). ONI is a
weak but highly significant linear predictor (r² ≈ 0.19): the relationship and
the 2-month lead are robust, but ONI alone explains only part of lake-level
variance — see the limitations in the methodology doc. Coefficients are
persisted to ``data/processed/layer1_coefficients.yaml`` so callers do not refit
per call.

Data dependencies (regenerate with the data scripts before fitting):
    poetry run python -m panama_model.data.fetch_oni
    poetry run python -m panama_model.data.fetch_gatun

Refit + persist coefficients:
    poetry run python -m panama_model.layers.enso_to_lake
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import yaml
from scipy.stats import linregress

FT_TO_M = 0.3048

REPO_ROOT = Path(__file__).resolve().parents[3]
ONI_CSV = REPO_ROOT / "data" / "processed" / "oni.csv"
LAKE_CSV = REPO_ROOT / "data" / "processed" / "gatun_lake_monthly.csv"
CLIM_CSV = REPO_ROOT / "data" / "processed" / "gatun_climatology.csv"
COEFF_PATH = REPO_ROOT / "data" / "processed" / "layer1_coefficients.yaml"

# Lag (months) by which ONI leads the lake anomaly. The lagged-correlation scan
# over the full 1965–2026 record (see notebooks/01_layer1_enso_lake_exploration.ipynb)
# peaks at exactly 2 months, confirming the hypothesised ~2–3 month lead.
DEFAULT_LAG_MONTHS = 2

# Forecast quarters Q3 2026 -> Q2 2028 (the model's forecast period).
FORECAST_QUARTERS: list[tuple[int, int]] = [
    (2026, 3),
    (2026, 4),
    (2027, 1),
    (2027, 2),
    (2027, 3),
    (2027, 4),
    (2028, 1),
    (2028, 2),
]

# Canonical single-winter-peak El Niño evolution, expressed as a fraction of the
# scenario's peak ONI, for each forecast quarter plus the seeding quarter that
# precedes the forecast window (needed for the lag look-back). Shape assumptions
# are documented in docs/methodology/layer1_enso_to_lake.md: an event developing
# through mid-2026, peaking in the 2026/27 boreal winter (DJF), and decaying
# through 2027.
SCENARIO_ONI_SHAPE: dict[tuple[int, int], float] = {
    (2026, 2): 0.30,  # seed quarter (pre-forecast), reflects observed mid-2026 rise
    (2026, 3): 0.55,
    (2026, 4): 0.90,
    (2027, 1): 1.00,  # peak (DJF)
    (2027, 2): 0.70,
    (2027, 3): 0.30,
    (2027, 4): 0.05,
    (2028, 1): 0.00,
    (2028, 2): 0.00,
}


def _month_index(year: int, month: int) -> int:
    """Return a monotonic month index for joining time series on a lag."""
    return year * 12 + (month - 1)


def _quarter_climatology_ft() -> dict[int, float]:
    """Quarterly Gatún climatology (ft, PLD), averaged from the monthly file.

    Reads ``data/processed/gatun_climatology.csv`` (produced by the data layer)
    and averages its monthly values into the four calendar quarters. Used to
    convert modeled anomalies back to absolute levels.
    """
    clim = pd.read_csv(CLIM_CSV).set_index("month")["clim_level_ft"]
    quarters = {1: (1, 2, 3), 2: (4, 5, 6), 3: (7, 8, 9), 4: (10, 11, 12)}
    return {q: float(clim.loc[list(months)].mean()) for q, months in quarters.items()}


def fit_model(lag_months: int = DEFAULT_LAG_MONTHS, save: bool = True) -> dict[str, float]:
    """Fit the lagged ONI -> lake-anomaly regression and (optionally) persist it.

    Args:
        lag_months: Months by which ONI leads the lake anomaly.
        save: If True, write coefficients to ``layer1_coefficients.yaml``.

    Returns:
        Dict of fitted coefficients and fit diagnostics.

    Raises:
        FileNotFoundError: If the processed ONI or lake CSVs are missing.
    """
    if not ONI_CSV.exists() or not LAKE_CSV.exists():
        raise FileNotFoundError(
            "Processed data missing. Run:\n"
            "  poetry run python -m panama_model.data.fetch_oni\n"
            "  poetry run python -m panama_model.data.fetch_gatun"
        )

    oni = pd.read_csv(ONI_CSV)
    lake = pd.read_csv(LAKE_CSV)
    oni["t"] = oni.apply(lambda r: _month_index(r["year"], r["month"]), axis=1)
    lake["t"] = lake.apply(lambda r: _month_index(r["year"], r["month"]), axis=1)

    # Pair lake anomaly at t with ONI at (t - lag_months).
    oni_lagged = oni.assign(t_target=oni["t"] + lag_months)
    merged = lake.merge(
        oni_lagged[["t_target", "oni_value"]], left_on="t", right_on="t_target", how="inner"
    )

    result = linregress(merged["oni_value"], merged["anomaly_m"])
    predicted = result.intercept + result.slope * merged["oni_value"]
    residuals = merged["anomaly_m"] - predicted
    rmse = float((residuals**2).mean() ** 0.5)
    mae = float(residuals.abs().mean())

    coeffs = {
        "slope_m_per_oni": float(result.slope),
        "intercept_m": float(result.intercept),
        "lag_months": int(lag_months),
        "r_value": float(result.rvalue),
        "r_squared": float(result.rvalue**2),
        "p_value": float(result.pvalue),
        "n_observations": int(len(merged)),
        "rmse_anomaly_m": rmse,
        "mae_anomaly_m": mae,
        "target": "gatun_lake_anomaly_m_vs_1991_2020_climatology",
        "fitted_on": date.today().isoformat(),
        "note": (
            "Fit on official ACP daily Gatun history (1965-present), aggregated "
            "to monthly anomalies. ONI is a weak but highly significant linear "
            "predictor (r2 ~ 0.19). See docs/methodology/layer1_enso_to_lake.md."
        ),
    }

    if save:
        COEFF_PATH.parent.mkdir(parents=True, exist_ok=True)
        with COEFF_PATH.open("w", encoding="utf-8") as handle:
            yaml.safe_dump(coeffs, handle, sort_keys=False)

    return coeffs


def load_coefficients() -> dict[str, float]:
    """Load persisted regression coefficients, fitting them if absent.

    Returns:
        The coefficient dict (as written by :func:`fit_model`).
    """
    if not COEFF_PATH.exists():
        return fit_model(save=True)
    with COEFF_PATH.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def predict_lake_level(oni_value: float, lag_months: int | None = None) -> float:
    """Predict the Gatún Lake level anomaly (meters) from an ONI value.

    The returned anomaly is relative to the 1991–2020 seasonal climatology.
    The ``lag_months`` argument documents the lead time embedded in the fit; it
    is accepted for API clarity but the prediction itself is the static
    regression line (the lag is applied when *selecting* which ONI value to
    pass in, e.g. in :func:`predict_for_scenario`).

    Args:
        oni_value: Oceanic Niño Index value (°C anomaly), already lag-shifted.
        lag_months: Lag in months; defaults to the fitted lag. A mismatch with
            the fitted lag raises, since the coefficients are lag-specific.

    Returns:
        Predicted lake-level anomaly in meters (negative = below seasonal normal).

    Raises:
        ValueError: If ``lag_months`` is given and differs from the fitted lag.
    """
    coeffs = load_coefficients()
    if lag_months is not None and lag_months != coeffs["lag_months"]:
        raise ValueError(
            f"Coefficients were fit with lag_months={coeffs['lag_months']}; "
            f"refit with fit_model(lag_months={lag_months}) to use a different lag."
        )
    return float(coeffs["intercept_m"] + coeffs["slope_m_per_oni"] * oni_value)


def compute_lake_level_from_oni(oni_index: float, lag_quarters: int = 1) -> float:
    """Compute Gatún Lake level anomaly from ONI (back-compatible wrapper).

    Retained for the original Layer 1 contract. Delegates to
    :func:`predict_lake_level`. ``lag_quarters`` is informational only — the
    fitted lag (in months) is carried by the persisted coefficients.

    Args:
        oni_index: Oceanic Niño Index value (°C anomaly), lag-shifted by caller.
        lag_quarters: Informational lag in quarters (default 1).

    Returns:
        Lake level anomaly in meters relative to the seasonal climatology.
    """
    return predict_lake_level(oni_index)


def predict_for_scenario(scenario_name: str) -> dict[str, object]:
    """Project quarterly Gatún Lake levels for a scenario, Q3 2026 -> Q2 2028.

    Builds a canonical El Niño ONI trajectory scaled to the scenario's peak ONI
    (midpoint of its peak range), applies the fitted lag, and returns both the
    lake-level anomaly and the absolute level per quarter.

    Args:
        scenario_name: One of the scenario names in ``scenarios.ALL_SCENARIOS``
            (e.g. "Moderate", "Strong", "Super").

    Returns:
        Dict with the scenario name, peak ONI used, and a list of per-quarter
        records: ``{"quarter", "oni", "anomaly_m", "anomaly_ft", "level_ft"}``.

    Raises:
        ValueError: If ``scenario_name`` is unknown.
    """
    from panama_model.scenarios import ALL_SCENARIOS

    scenario = next((s for s in ALL_SCENARIOS if s.name == scenario_name), None)
    if scenario is None:
        known = ", ".join(s.name for s in ALL_SCENARIOS)
        raise ValueError(f"Unknown scenario '{scenario_name}'. Known: {known}.")

    coeffs = load_coefficients()
    lag_months = int(coeffs["lag_months"])
    # Round the fitted month-lag to the nearest whole quarter for quarterly work.
    lag_quarters = round(lag_months / 3)

    peak_oni = (scenario.oni_peak_min + scenario.oni_peak_max) / 2.0

    # Build the scenario's quarterly ONI path (including the seed quarter).
    oni_path = {qkey: peak_oni * frac for qkey, frac in SCENARIO_ONI_SHAPE.items()}
    quarter_climatology_ft = _quarter_climatology_ft()

    quarter_order = sorted(SCENARIO_ONI_SHAPE.keys())
    projections = []
    for year, quarter in FORECAST_QUARTERS:
        idx = quarter_order.index((year, quarter))
        lagged_key = quarter_order[idx - lag_quarters] if idx - lag_quarters >= 0 else None
        driving_oni = oni_path[lagged_key] if lagged_key is not None else oni_path[quarter_order[0]]
        anomaly_m = predict_lake_level(driving_oni)
        anomaly_ft = anomaly_m / FT_TO_M
        level_ft = quarter_climatology_ft[quarter] + anomaly_ft
        projections.append(
            {
                "quarter": f"{year}-Q{quarter}",
                "oni": round(driving_oni, 3),
                "anomaly_m": round(anomaly_m, 3),
                "anomaly_ft": round(anomaly_ft, 2),
                "level_ft": round(level_ft, 2),
            }
        )

    return {
        "scenario": scenario.name,
        "peak_oni": peak_oni,
        "lag_months": lag_months,
        "projections": projections,
    }


def main() -> None:
    """Refit the regression and print coefficients + a sample projection."""
    coeffs = fit_model(save=True)
    print("Fitted Layer 1 coefficients:")
    for key, value in coeffs.items():
        print(f"  {key}: {value}")
    print(f"\nSaved to {COEFF_PATH}")


if __name__ == "__main__":
    main()
