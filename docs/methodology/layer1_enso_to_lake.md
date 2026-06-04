# Layer 1 methodology — ENSO → Gatún Lake level

## Goal

Translate El Niño intensity (the NOAA Oceanic Niño Index, ONI) into a **Gatún
Lake water-level anomaly**, which Layer 2 then maps to canal draft and transit
capacity. Physical chain: warm ENSO (high ONI) → suppressed rainfall over the
Panama Canal watershed → the reservoir draws down a few months later. The
modeled relationship is therefore **negative and lagged**.

## Data sources

| Input | Source doc | Coverage |
|-------|-----------|----------|
| ONI (3-month SST anomaly, Niño 3.4) | [`01_noaa_oni.md`](../sources/01_noaa_oni.md) | 1950 → present |
| **Gatún Lake daily level (official ACP)** | [`02_gatun_lake.md`](../sources/02_gatun_lake.md) | 1965 → present, daily |

The lake target is the **monthly anomaly** = monthly-mean level − 1991–2020
monthly climatology, which removes the strong annual wet/dry-season cycle and
isolates the ENSO signal. (After dropping `0.0`-ft sensor dropouts: 727 monthly
points.)

> **History.** Layer 1 was first calibrated on 8 hand-curated 2023–25 observations
> because no bulk Gatún series seemed downloadable; the official ACP daily CSV
> (1965–present) was found on 2026-06-04 and now drives the fit. The full record
> *revised the slope down ~5×* — see "Why the numbers changed" below.

## Modeling approach

A **lagged simple linear regression** (per project principle: transparency over
sophistication — no ML):

```
lake_anomaly_m(t) = intercept + slope · ONI(t − lag_months)
```

- **Anomaly, not absolute level**, so the seasonal cycle does not contaminate
  the fit. Absolute level is recovered as `climatology(month) + anomaly`.
- **Units:** meters for the anomaly (model contract); underlying data is ft/PLD.

### Lag choice

A lagged-correlation scan (lags 0–12 months; see
`notebooks/01_layer1_enso_lake_exploration.ipynb`) over the full 1965–2026 record
gives the strongest negative correlation at **lag = 2 months** (and 2–3 months
are nearly tied), confirming the hypothesised ~2–3 month lead.

## Fitted coefficients

Fit on the full ACP record (`data/processed/layer1_coefficients.yaml`):

| Coefficient | Value |
|-------------|-------|
| slope | **−0.229 m per °C ONI** (≈ −0.75 ft/°C) |
| intercept | **+0.045 m** |
| lag | **2 months** |
| r | −0.434 |
| r² | **0.189** |
| p-value | 8.3 × 10⁻³⁵ |
| n | 727 months |
| RMSE (anomaly) | 0.41 m (1.34 ft) |

Interpretation: each +1.0 °C of ONI lowers the monthly-mean lake by **~0.23 m
(~0.75 ft)** two months later. The relationship is **highly significant but
weak** — ONI explains only ~19% of monthly lake-anomaly variance.

### Why the numbers changed (vs the earlier curated fit)

The first fit (8 points, 2023–24 only) gave slope −1.20 m/°C and r² 0.75. That
single super-event — amplified by an independent record Amazon drought — had a
far steeper apparent response than the true long-run ENSO sensitivity. The
60-year fit is the trustworthy one; the earlier value was a small-sample overfit
(exactly the limitation we had flagged).

## Validation against 2024

Over the full record, predicted vs observed monthly anomaly gives **RMSE = 1.34
ft**. Restricting to the **2024 calendar year** (n = 12 months, the El Niño
drawdown + recovery): **RMSE = 2.05 ft**, and the model correctly reads
below-normal throughout the drawdown. Now genuinely *out-of-sample-capable*: the
2024 months are a tiny fraction of the 727-month fit.

## Scenario projection

`predict_for_scenario()` builds a canonical single-winter-peak El Niño ONI path
(developing through mid-2026, peaking in the 2026/27 DJF, decaying through 2027),
scaled to each scenario's **peak ONI = midpoint of its range** (Moderate 1.25,
Strong 1.75, Super 2.5), applies the 2-month lag, and adds back the quarterly
climatology. Projected minimum levels (≈2027-Q2 dry season):

| Scenario | Min level |
|----------|-----------|
| Moderate | ~83.0 ft |
| Strong   | ~82.6 ft |
| Super    | ~82.1 ft |

Monotone in event strength, with the trough in the late dry season, as expected.

## Limitations (what the model does NOT capture)

1. **⚠️ Understates canal-relevant extremes.** This is the most important caveat.
   The model predicts the *monthly-mean* anomaly with an *average* sensitivity,
   so it projects mild troughs (~82 ft) — yet strong/super El Niños historically
   drove dry-season **minima** to ~78 ft (1998, 2016) and forced draft
   restrictions. A regression of *dry-season minimum vs peak ONI* is steeper
   (≈ −1.0 ft/°C, r² ≈ 0.28) but **still** under-predicts those extremes. Treat
   Layer 1's output as a conservative *central* estimate of the seasonal mean,
   **not** a worst-case dry-season low. (Candidate improvement: model the
   dry-season minimum and/or add a nonlinear/threshold term — see below.)
2. **ONI is a weak predictor (r² ≈ 0.19).** El Niño raises the *risk* of a low
   lake, but rainfall variability, the Amazon co-driver, watershed conditions and
   ACP management explain most of the variance.
3. **No multi-year carryover.** Real droughts deplete storage cumulatively; a
   static `anomaly = f(ONI)` map misses this.
4. **Residual non-stationarity.** Deseasonalising removes the annual cycle but
   not the multi-decade trend from rising water demand (2016 expansion) or the
   ACP's active conservation/management response (see
   `docs/sources/03_acp_elnino_response_for_article.md`).
5. **Linear extrapolation** beyond the calibrated ONI range remains directional only.

## How to refit

After updating the data (`fetch_oni` and/or `fetch_gatun`):

```bash
poetry run python -m panama_model.data.fetch_oni
poetry run python -m panama_model.data.fetch_gatun
poetry run python -m panama_model.layers.enso_to_lake   # refits + rewrites layer1_coefficients.yaml
```

To explore a different lag: `fit_model(lag_months=N, save=True)`.
