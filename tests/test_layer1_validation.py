"""
Layer 1 validation: ONI -> Gatún Lake level regression.

Sanity checks (not precision unit tests) against the official ACP daily Gatún
history (1965–present), aggregated to monthly anomalies. We assert that:

1. The fitted relationship has the physically expected sign (El Niño -> lower
   lake) and is statistically significant, while acknowledging it is *weak*
   (ONI explains only ~19% of monthly variance).
2. Predictions track observed levels within a documented tolerance, both over
   the full record and specifically through the 2024 El Niño, and we surface
   those numbers (RMSE / MAE) so they can be cited honestly.
3. Scenario projections are monotone in event strength.

Run:
    poetry run pytest tests/test_layer1_validation.py -v -s
"""

from __future__ import annotations

import math

import pandas as pd
import pytest

from panama_model.layers import enso_to_lake

# Tolerance for the full-record fit, in feet. RMSE is reported regardless.
RMSE_TOLERANCE_FT = 2.0

FT_TO_M = enso_to_lake.FT_TO_M


def _validation_frame() -> pd.DataFrame:
    """Pair each monthly lake anomaly with its lag-shifted ONI driver."""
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


def test_relationship_sign_and_significance() -> None:
    """El Niño lowers the lake: slope negative, highly significant (if weak)."""
    coeffs = enso_to_lake.load_coefficients()
    assert coeffs["slope_m_per_oni"] < 0, "ONI -> lake slope must be negative"
    assert coeffs["p_value"] < 1e-3, "Relationship should be statistically significant"
    # It is real but modest — guard against an implausibly strong (over-fit) claim.
    assert 0.1 < coeffs["r_squared"] < 0.6


def test_full_record_fit_within_tolerance() -> None:
    """Predictions track the 1965–2026 monthly anomalies within tolerance."""
    merged = _validation_frame()
    errors_ft = (merged["anomaly_m"] - merged["pred_anomaly_m"]) / FT_TO_M
    rmse_ft = math.sqrt((errors_ft**2).mean())
    mae_ft = errors_ft.abs().mean()
    print(f"\nFull-record fit (n={len(merged)}): RMSE={rmse_ft:.2f} ft, MAE={mae_ft:.2f} ft")
    assert rmse_ft < RMSE_TOLERANCE_FT, f"Full-record RMSE {rmse_ft:.2f} ft exceeds tolerance"


def test_2024_event_tracked() -> None:
    """Through the 2024 El Niño the model should read clearly below normal."""
    merged = _validation_frame()
    y2024 = merged[merged["year"] == 2024]
    assert not y2024.empty
    errors_ft = (y2024["anomaly_m"] - y2024["pred_anomaly_m"]) / FT_TO_M
    rmse_ft = math.sqrt((errors_ft**2).mean())
    print(f"2024 validation (n={len(y2024)}): RMSE={rmse_ft:.2f} ft")
    # The model should predict a negative anomaly during the 2024 drawdown...
    assert y2024["pred_anomaly_m"].min() < 0
    # ...and observed 2024 levels were indeed below the seasonal normal.
    assert y2024["anomaly_ft"].min() < -1.0
    assert rmse_ft < 3.5, f"2024 RMSE {rmse_ft:.2f} ft unexpectedly large"


def test_predictions_negative_under_el_nino() -> None:
    """Any El Niño-range ONI should yield a below-normal predicted anomaly."""
    assert enso_to_lake.predict_lake_level(1.0) < 0
    assert enso_to_lake.predict_lake_level(2.0) < enso_to_lake.predict_lake_level(1.0)


def test_scenarios_monotone_in_strength() -> None:
    """Deeper El Niño -> deeper minimum lake level (Moderate > Strong > Super)."""
    mins = {}
    for name in ("Moderate", "Strong", "Super"):
        proj = enso_to_lake.predict_for_scenario(name)
        mins[name] = min(p["level_ft"] for p in proj["projections"])
    assert mins["Moderate"] > mins["Strong"] > mins["Super"]


def test_unknown_scenario_raises() -> None:
    """An unknown scenario name should fail loudly."""
    with pytest.raises(ValueError):
        enso_to_lake.predict_for_scenario("Mild")
