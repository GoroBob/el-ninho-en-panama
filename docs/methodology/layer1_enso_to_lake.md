# Layer 1 methodology — ENSO → Gatún Lake level

## Goal

Translate El Niño intensity (the NOAA Oceanic Niño Index, ONI) into a **Gatún
Lake water-level anomaly**, which Layer 2 then maps to canal draft and transit
capacity. The physical chain: warm ENSO (high ONI) → suppressed rainfall over
the Panama Canal watershed → the reservoir draws down a few months later. So the
modeled relationship is **negative and lagged**.

## Data sources

| Input | Source doc | Coverage |
|-------|-----------|----------|
| ONI (3-month SST anomaly, Niño 3.4) | [`01_noaa_oni.md`](../sources/01_noaa_oni.md) | 1950 → present (complete) |
| Gatún Lake level (curated) | [`02_gatun_lake.md`](../sources/02_gatun_lake.md) | 8 monthly obs, 2023-08 → 2026-06 |
| Gatún 5-yr monthly climatology (ACP) | [`02_gatun_lake.md`](../sources/02_gatun_lake.md) | seasonal baseline |

The lake target is the **anomaly** = observed level − ACP 5-year monthly
climatology, which removes the strong annual wet/dry-season cycle and isolates
the ENSO signal.

## Modeling approach

A **lagged simple linear regression** (per project principle: transparency over
sophistication — no ML):

```
lake_anomaly_m(t) = intercept + slope · ONI(t − lag_months)
```

- **Anomaly, not absolute level**, so the seasonal cycle does not contaminate
  the fit. Absolute level is recovered as `climatology(month) + anomaly`.
- **Units:** meters for the anomaly (model contract); the underlying ACP data is
  feet/PLD (1 ft = 0.3048 m).

### Lag choice

A lagged-correlation scan (lags 0–6 months; see
`notebooks/01_layer1_enso_lake_exploration.ipynb`) gives the strongest negative
correlation at **1–2 months** (r ≈ −0.95 to −0.87), confirming the hypothesised
~2–3 month lead. We adopt **lag = 2 months** because it sits inside the
hypothesised window, uses the **full** 8-observation sample (lag 1 drops an edge
point to n=7), and is therefore more robust.

## Fitted coefficients

Fit on the 2023–2025 El Niño drawdown-and-recovery cycle
(`data/processed/layer1_coefficients.yaml`):

| Coefficient | Value |
|-------------|-------|
| slope | **−1.200 m per °C ONI** |
| intercept | **+0.303 m** |
| lag | **2 months** |
| r | −0.866 |
| r² | 0.751 |
| p-value | 0.0054 |
| n | 8 |

Interpretation: each +1.0 °C of ONI (≈ one El Niño category) lowers the lake by
**~1.2 m (~3.9 ft)** two months later.

## Validation against 2024

Predicted vs observed lake anomaly for the calibration points (the 2024 event
dominates the sample):

| Month | ONI(t−2) | Predicted (ft) | Observed (ft) |
|-------|---------:|---------------:|--------------:|
| 2023-08 | +0.84 | −2.3 | −5.4 |
| 2023-09 | +1.12 | −3.4 | −5.5 |
| 2023-11 | +1.60 | −5.3 | −5.5 |
| 2024-03 | +1.92 | −6.6 | −4.6 |
| 2024-04 | +1.62 | −5.4 | −4.8 |
| 2024-08 | +0.22 | +0.1 |  0.0 |
| 2025-02 | −0.42 | +2.6 | +3.6 |
| 2026-06 | +0.48 | −0.9 | +1.1 |

**Error metric: RMSE = 1.70 ft (0.52 m), MAE = 1.37 ft (0.42 m).** Against the
lake's ~5 ft operating band this is a reasonable fit, and the model reproduces
the key features of 2024: a deep negative anomaly through the dry season and a
return toward normal by Aug 2024.

> **Honesty note:** because the only reliable lake data lies *inside* the
> 2023–25 event, this is an **in-sample** check, not out-of-sample validation.
> The residuals also show the linear fit *lagging the lake's own dynamics* — it
> over-predicts the drop at peak ONI (Mar 2024) because the real lake integrates
> rainfall and bottoms out more gradually than ONI does.

## Scenario projection

`predict_for_scenario()` builds a canonical single-winter-peak El Niño ONI path
(developing through mid-2026, peaking in the 2026/27 DJF, decaying through 2027),
scaled to each scenario's **peak ONI = midpoint of its range** (Moderate 1.25,
Strong 1.75, Super 2.5), applies the 2-month lag (≈1 quarter at quarterly
resolution), and adds back the quarterly climatology. Projected minimum levels:

| Scenario | Min level (≈2027-Q2) |
|----------|----------------------|
| Moderate | ~79.9 ft |
| Strong   | ~78.0 ft |
| Super    | ~75.0 ft |

These are monotone in event strength and place the trough in the late dry season,
as physically expected.

## Limitations (what the model does NOT capture)

1. **Tiny, single-event, in-sample calibration** (n=8, one ENSO cycle). Slope/
   intercept are sensitive to individual points, including two `approx` values.
2. **Linear extrapolation.** Beyond the calibrated ONI range (~−0.4 to +2.0) the
   line keeps going — the Super scenario implies ~75 ft, below anything observed.
   Treat extreme-low projections as directional, not literal.
3. **No multi-year carryover.** Real droughts deplete storage cumulatively; a
   second dry El Niño year starts lower. A static `anomaly = f(ONI)` map misses this.
4. **No water management / engineering.** Ignores ACP conservation measures,
   draft-cap feedback, the (future) Río Indio reservoir, dredging, and the Amazon-
   drought co-driver that worsened 2023–24 independently of ENSO.
5. **Climatology baseline includes drought years** (2021–25), so it is depressed
   vs a true long-term normal; anomalies are conservative.
6. **Missing 1997-98 / 2015-16 lake levels** — could not be obtained numerically,
   so the strongest historical analogues are not in the fit.

## How to refit

After updating `data/processed/oni.csv` and/or `data/processed/gatun_lake_monthly.csv`:

```bash
poetry run python -m panama_model.layers.enso_to_lake   # refits + rewrites layer1_coefficients.yaml
```

To explore a different lag: `fit_model(lag_months=N, save=True)`.
