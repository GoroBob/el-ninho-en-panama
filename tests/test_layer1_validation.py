"""
Layer 1 validation: ONI -> Gatún Lake level regression against 2024.

This is a *sanity check*, not a precision unit test. The model is calibrated on
a small curated set of 2023–2025 observations (the project's 2024 El Niño
anchor), so we assert only that:

1. The fitted relationship has the physically expected sign and rough magnitude
   (El Niño -> lower lake).
2. Predictions reproduce the observed 2024 drawdown to within a documented
   tolerance (RMSE / MAE), and we surface those numbers so they can be cited in
   the methodology write-up.
3. Scenario projections are monotone in event strength and stay physically
   plausible.

Run:
    poetry run pytest tests/test_layer1_validation.py -v -s
"""

from __future__ import annotations

import math

import pandas as pd
import pytest

from panama_model.layers import enso_to_lake

# Tolerance for the 2024 validation, in feet. The lake's full operating band is
# ~5 ft; we accept ~2 ft RMSE as "reasonable" for an illustrative single-event
# calibration. (RMSE is reported regardless so it can be cited honestly.)
RMSE_TOLERANCE_FT = 2.5

FT_TO_M = enso_to_lake.FT_TO_M


def _validation_frame() -> pd.DataFrame:
    """Pair each observed 2024 lake anomaly with its lag-shifted ONI driver."""
    coeffs = enso_to_lake.load_coefficients()
    lag = int(coeffs["lag_months"])

    oni = pd.read_csv(enso_to_lake.ONI_CSV)
    lake = pd.read_csv(enso_to_lake.LAKE_CSV)
    oni["t"] = oni.apply(lambda r: enso_to_lake._month_index(r["year"], r["month"]), axis=1)
    lake["t"] = lake.apply(lambda r: enso_to_lake._month_index(r["year"], r["month"]), axis=1)

    oni_lagged = oni.assign(t_target=oni["t"] + lag)
    merged = lake.merge(
        oni_lagged[["t_target", "oni_value"]], left_on="t", right_on="t_target", how="inner"
    )
    merged["pred_anomaly_m"] = merged["oni_value"].apply(enso_to_lake.predict_lake_level)
    return merged


def test_relationship_sign_and_strength() -> None:
    """El Niño should lower the lake: slope negative, fit not trivially weak."""
    coeffs = enso_to_lake.load_coefficients()
    assert coeffs["slope_m_per_oni"] < 0, "ONI -> lake slope must be negative"
    assert coeffs["r_squared"] > 0.5, "Calibration fit unexpectedly weak"


def test_2024_drawdown_reproduced() -> None:
    """Predictions should track the observed 2023–2025 levels within tolerance."""
    merged = _validation_frame()
    errors_ft = (merged["anomaly_m"] - merged["pred_anomaly_m"]) / FT_TO_M
    rmse_ft = math.sqrt((errors_ft**2).mean())
    mae_ft = errors_ft.abs().mean()

    # Surface the numbers (visible with pytest -s) for the methodology doc.
    print(f"\nLayer 1 validation (n={len(merged)}): RMSE={rmse_ft:.2f} ft, MAE={mae_ft:.2f} ft")
    for _, row in merged.iterrows():
        obs_ft = row["anomaly_ft"]
        pred_ft = row["pred_anomaly_m"] / FT_TO_M
        print(
            f"  {int(row['year'])}-{int(row['month']):02d}: "
            f"ONI {row['oni_value']:+.2f} -> pred {pred_ft:+.1f} ft / obs {obs_ft:+.1f} ft"
        )

    assert rmse_ft < RMSE_TOLERANCE_FT, f"2024 RMSE {rmse_ft:.2f} ft exceeds {RMSE_TOLERANCE_FT} ft"


def test_2024_dry_season_low_predicted() -> None:
    """The Apr-2024 dry-season trough (ONI still elevated) should read clearly low."""
    # FMA 2024 ONI (= +1.26) leads the Apr-2024 lake level by the fitted 2-month lag.
    pred_m = enso_to_lake.predict_lake_level(1.26)
    pred_ft = pred_m / FT_TO_M
    assert pred_ft < -2.0, "Expected a pronounced negative anomaly at peak-decay ONI"


def test_scenarios_monotone_in_strength() -> None:
    """Deeper El Niño -> deeper minimum lake level (Moderate > Strong > Super)."""
    mins = {}
    for name in ("Moderate", "Strong", "Super"):
        proj = enso_to_lake.predict_for_scenario(name)
        mins[name] = min(p["level_ft"] for p in proj["projections"])
    assert mins["Moderate"] > mins["Strong"] > mins["Super"]
    # Sanity: even the Moderate trough dips below the ~84 ft seasonal normal.
    assert mins["Moderate"] < 84.0


def test_unknown_scenario_raises() -> None:
    """An unknown scenario name should fail loudly."""
    with pytest.raises(ValueError):
        enso_to_lake.predict_for_scenario("Mild")
