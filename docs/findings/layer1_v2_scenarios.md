# Layer 1 v2 — dry-season scenario forecasts (2026-27 & 2027-28)

Output of the Monte Carlo scenario engine (`src/panama_model/scenarios/dry_season.py`)
combining the regime classifier (task 2) and the analog trajectory + management
pipeline (task 3), driven by the NOAA ENSO forecast and ACP starting-level proxy
(task 1). Numbers below are from 5,000 trials/horizon (notebook
`notebooks/02_layer1_v2_scenarios.ipynb`); Monte Carlo noise on the tail
probabilities is ~±0.5 pp.

## Central forecast — 2026-27

| Metric | Value |
|--------|-------|
| Dry-season minimum (median) | **82.6 ft** (p10 81.0, p25 81.8, p75 83.8, p90 84.7) |
| P(cross 83 ft) | ~58% |
| P(cross 80 ft, "severe-ish") | **~3.6%** |
| P(cross 79 ft, severe restrictions) | **~1.3%** |
| Regime mix | **R2 ~70%, R1 ~21%, unexpected-crash ~9%, R3 ~0%** |
| Implied transit-day reduction (PROVISIONAL) | mean ~0.3, worst ~3.7 (placeholder; Layer 3 replaces) |

**Key structural result:** because the lake starts the dry season high (ACP's
Aug-5 proxy of 84.8 ft + the historical +2.33 ± 1.31 ft Aug→Dec refill → a Dec-1
distribution of ~85–89 ft), **a compounded crash (R3) is effectively impossible in
2026-27** — every trial starts above the 84.5 ft R3 cut. Even a Super El Niño from
this start is R2 ("stressed but buffered", the 1973/1983 defended-Super regime),
not a crash. The only path to a sub-81 ft 2026-27 is the **rainfall-driven
unexpected crash** (~9% residual, the 2014/2019 analogs) — that is the entire
left tail this year.

## Horizon-1 R3 bimodality

**Not applicable in 2026-27**: R3 ≈ 0% of trials (high start precludes it). The
bimodal R3 failure structure manifests in **2027-28** (below) and in the
"weak-refill" sensitivity is still absent (see sensitivity — start stays ≥ 84.5).

## Central forecast — 2027-28 (depends on 2026-27 and the 2026 wet season)

| Metric | Value |
|--------|-------|
| Dry-season minimum (median) | **82.0 ft** (p10 79.7, p90 85.3) |
| P(cross 80 ft) | **~14.8%** |
| P(cross 79 ft, severe) | **~2.2%** |
| Regime mix | R1 ~55%, R2 ~19%, **R3 ~6.5%**, R4-fallback ~11%, unexpected ~8% |

### Compound (back-to-back) risk — 2027-28 conditioned on 2026-27

| 2026-27 outcome | 2027-28 median min | 2027-28 p10 min | P(2027-28 severe < 79) |
|-----------------|--------------------|-----------------|------------------------|
| mild (> 83 ft) | 83.7 ft | 80.9 ft | **0.5%** |
| moderate (80–83 ft) | 81.0 ft | 79.4 ft | ~3.6% |
| **severe (< 80 ft)** | 79.9 ft | 79.0 ft | **~13%** |

The compound signal is the headline: **a bad 2026-27 raises 2027-28 severe-crisis
probability ~25×** (0.5% → ~13%). The danger is a *two-year* event.

### 2027-28 R3 is bimodal (two distinct failure modes)

Of 2027-28 trials that fall into R3, the dry-season minimum splits into:
- **Super-driven mode** ~**51%**, median **79.2 ft** (1998/2016-grade) — starts near
  84 ft but a strong El Niño + the analog's deep crash;
- **Carryover-driven mode** ~**49%**, median **80.5 ft** (2020/2024-grade) — a more
  depleted start, milder ENSO.

These are **not** a smooth gradient — present them as two modes (histogram in the
notebook), never as one Gaussian band.

## What drives outcome variance (ranked)

1. **2026 wet-season refill** (the Aug→Dec / Apr→Dec starting condition) — dominates
   both horizons; it decides whether the lake can even reach the crash regime.
2. **2026-27 ENSO peak strength** — sets R1 vs R2 and the depth of the 2026-27 draw.
3. **2027-28 ENSO branch assumption** (the non-NOAA 33/34/33) — matters only for
   the compound tail, and only when the start is already depleted.

## Honest limitations

- **Small analog pools:** R2 (n=6), R3 (n=4). The R3 ensemble is a mixture of four
  real events → output is lumpy/bimodal, not smoothly Gaussian. R2/R3 trajectories
  carry a `small_sample` flag.
- **R4 has no analogs (n=0):** modeled via a documented fallback (R1 routine
  drawdown shape from the depleted start), not invented or interpolated.
- **No rainfall data:** the unexpected-crash residual (~10%) stands in for
  rainfall-driven surprises the model cannot see (2014/2019). It is a flat
  probability, not a rainfall model.
- **NOAA horizon:** the RONI category forecast is reliable only to ~9 months, so
  **2027-28 ENSO is an assumption**, not a forecast (configurable 3-branch).
- **RONI→ONI offset is an approximation** (~0 at neutral → +0.5 near Super); the
  historical ONI/RONI corr is 0.96 but the high-end gap is uncertain.
- **Management response is mechanical**, calibrated to *already-managed* history;
  its above-floor rates are light and its real bite is the 78 ft floor (out of
  sample). The implied transit-day reduction is a **placeholder** for Layer 3.

## Executive summary (paste-ready)

> Based on current NOAA forecasts and ACP's reported lake state, the **2026-27 dry
> season is most likely to bottom around 82–83 ft, with only ~3.6% probability of
> crossing the 80 ft severe-restrictions threshold** — the canal starts the season
> too full for a compounded crash, so this year's tail risk is essentially a
> rainfall failure, not El Niño itself. The **2027-28 dry season carries roughly a
> 2–3% baseline probability of a 2024-grade-or-worse crisis, but that jumps to
> ~13% if 2026-27 draws the lake down and the 2026 wet season under-delivers** —
> the real danger is a back-to-back, two-year compound event. And the crash risk is
> **bimodal**: most adverse scenarios land in the 80–82 ft range (painful but
> managed), while a smaller, non-trivial tail lands at 78–79 ft (severe
> restrictions matching 1998/2016). The single most important driver is whether the
> 2026 wet season refills the lake; El Niño strength is secondary.
