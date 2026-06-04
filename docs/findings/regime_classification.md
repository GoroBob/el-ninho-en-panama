# Layer 1 regime classification (task 2)

Defines and applies the **regime classifier** that replaces the linear
regression at the core of Layer 1. Deterministic classifier only — the
trajectory sampler (task 3) and scenario engine (task 4) come later.

- **Module:** `src/panama_model/layers/regimes.py`
- **Labeled history:** `data/processed/historical_regimes.csv` (61 dry seasons)
- **Tests:** `tests/test_regimes.py` (15 passing)

## The four regimes

| Regime | Definition | Meaning |
|--------|------------|---------|
| **R1 Routine** | start ≥ 84.0 ft AND peak ONI < 1.5 | buffered; no crash expected |
| **R2 Stressed but buffered** | start ≥ 84.0 ft AND peak ONI ≥ 1.5 | strong/super ENSO, usually buffered |
| **R3 Compounded crash** | start < 84.0 ft AND peak ONI ≥ 0.5 | depleted start + El Niño → catastrophic |
| **R4 Depleted routine** | start < 84.0 ft AND peak ONI < 0.5 | low start, neutral/La Niña |

"Start" = Gatún level on 1 December of the prior calendar year. The [84.0, 85.0)
band is the buffer zone (classified by ONI only: R1 if < 1.5 else R2).

## Final thresholds — kept at the proposed hypotheses (84.0 / 85.0)

The proposed thresholds were retained **unchanged**. I evaluated the one
authorized tweak (raising the R3 start cut 84.0 → 84.5) and **did not apply it**:

- A 84.5 cut gives a *visibly cleaner* separation — R2 outcomes become
  [81.6, 83.6] ft and R3 outcomes [78.5, 80.5] ft, non-overlapping — and would
  bring R3 to n=4 (avoiding its sample warning) and R2 to n=6 (matching the
  task's expected counts).
- **But only 2 historical events change label** (1998 and 2016), and they share
  an *identical* start value (84.11 ft) — so the shift fits a single boundary
  point. The task authorizes a shift only when ≥ 3 events change for the better;
  that bar is **not** met, so per the task's own governance I left the thresholds
  as specified and flag 84.5 as a **recommendation for human review** (see
  Ambiguities). The within-R2 spread this leaves is real signal and is better
  handled by the task-3 outcome distribution + the unexpected-crash residual than
  by moving a threshold to fit two points.

## Historical regime counts (61 dry seasons, 1965–2025)

| Regime | n | Notes |
|--------|---|-------|
| R1 | 49 | dominant — the lake is almost always high on 1 Dec |
| R2 | 8 | 1966, 1973, 1983, 1988, 1992, 1998, 2010, 2016 |
| R3 | **2** | 2020, 2024 — **⚠ SAMPLE-SIZE WARNING (< 3)** |
| R4 | **0** | none — **⚠ SAMPLE-SIZE WARNING (< 3)** |
| null | 2 | 1965, 2003 (missing prior-Dec-1 level) |

**Important structural finding.** Because the starting variable is the **1-Dec
level** — and the lake is reliably refilled by December (mean Aug→Dec rise +2.3
ft) — "low start" is rare. Only 2020 and 2024 (post-2016-expansion multi-year
droughts) had a depleted December, so **R3 has just 2 examples and R4 is empty**.
The model's crash discrimination therefore rests mostly on R2 (buffer-zone strong
ENSO) plus the unexpected-crash residual. The task's expected counts (R3 ~6,
R4 ~15) assumed a starting variable that is low far more often than 1-Dec level
actually is. This is a limitation to weigh in task 3/4 (e.g. whether to redefine
the starting variable or widen R3).

## Unexpected-crash residual

`UNEXPECTED_CRASH_PROBABILITY = 0.102`, with `is_unexpected_crash = True` for an
**R1** year (high start + no/mild ENSO, where the model expects *no* crash) whose
observed minimum still fell below 82 ft. Calibration cases (R1, min < 82 ft):

| Year | start ft | peak ONI | min ft | ENSO |
|------|---------|----------|--------|------|
| 1977 | 85.85 | 0.86 | 81.33 | Weak |
| 2014 | 85.89 | 0.15 | 81.52 | Neutral |
| 2017 | 88.21 | 0.49 | 81.51 | Neutral |
| 2019 | 88.47 | 0.97 | 80.73 | Weak |
| 2023 | 88.78 | 0.27 | 81.92 | Neutral |

5 / 49 R1 years = **10.2%**. This is **above the task's 5–8% guess** because the
record contains 5 such rainfall-driven surprises, not just the 2 named (2014,
2019). These are the residual the two inputs cannot explain; task 3/4 should add
an independent ~10% chance of a sub-82 dip even in R1.

## Verification (validation criteria)

- ✅ Catastrophic events in R2/R3: **1998 R2, 2016 R2, 2020 R3, 2024 R3** (none R1/R4).
- ✅ Protected Super **1973 → R2**.
- ✅ **2014 and 2019 → is_unexpected_crash = True**.
- ✅ Non-null label for every year with non-null inputs; only **1965, 2003** null
  (missing 1-Dec level — documented, not guessed).
- ⚠ Sample-size warnings raised for **R3 (n=2)** and **R4 (n=0)**.

## Ambiguities / boundary cases

- **1998 & 2016 (the key tension).** Start = 84.11 ft (just inside the buffer
  zone) with very strong ENSO; both crashed to ~78.5 ft yet classify as **R2**,
  alongside the *protected* 1973 (82.7 ft min). R2's outcome range is thus wide
  ([78.5, 83.6]). The 84.5 cut would move them to R3 (crash) for a clean split —
  **recommended for human review** (blocked here by the ≥3-event rule). Until
  then, R2 carries a fat lower tail that task 3 must model.
- **1966 (start 87.21, ONI 1.98) → R2** with a mild outcome (83.6 ft): a high
  start fully buffered a near-super event — supports keeping the high-start/R2
  split rather than calling all strong ENSO a crash.
- **null years 1965, 2003**: no 1-Dec prior level (1965 pre-record; 2003's
  1-Dec-2002 fell in a sensor-dropout). Left null.

## Issue A — starting-level proxy (Aug-5 vs 1-Dec): **Approach 2 (project a distribution)**

The ACP forward projection ends 2026-08-05 (84.8 ft); the classifier wants the
1-Dec level. Empirically the lake rises **+2.33 ± 1.31 ft** from Aug-5 to Dec-1
(n=60, 1965–2025, always positive: range +0.15 to +5.43). Chosen **Approach 2**:
treat 1-Dec as a *distribution* `Aug5 + drift` and let the task-4 Monte Carlo
**bootstrap-resample** the empirical deltas (stored in
`data/processed/aug_to_dec_drift.json`; summary constants in `regimes.py`). This
propagates starting-condition uncertainty into the same probabilistic engine that
draws peak ONI — more honest than a single additive correction (Approach 1),
which would understate the spread. For 2026-27 this implies a 1-Dec-2026 level of
~87.1 ft (≈ 84.8 + 2.33), i.e. a **high start** is most likely — but the lower
tail (~85.8 ft) still sits in/near the buffer zone, which task 4 will sample.

> Historical labeling is unaffected: every historical year uses its **actual**
> 1-Dec level. The proxy matters only for the 2026-27 forecast (task 4).

## Issue B — ONI vs RONI: **option (b) (keep ONI for history; translate forecast in task 4)**

NOAA's forecast probabilities are RONI-based; the historical record uses absolute
ONI. Over 1950–2026 (n=916 overlapping seasons): **corr = 0.96** (≥ 0.95) and
**mean |ONI − RONI| = 0.18 °C** (< 0.20). Both criteria for **option (b)** are
met, so historical regimes are labeled on **absolute ONI**, and task 4 will
translate NOAA's RONI-based category probabilities to ONI.

**Caveat that task 4 must honor:** the divergence is *not* uniform — it grows with
warming and is largest at the high (Super) end in recent years:

| Event | peak ONI | peak RONI | ONI − RONI |
|-------|---------|-----------|------------|
| 1998 | +2.40 | +2.38 | +0.02 |
| 2016 | +2.75 | +2.37 | +0.38 |
| 2024 | +2.06 | +1.49 | +0.57 |

A "Very Strong / RONI ≥ 2.0" forecast bin corresponds to a somewhat **higher**
ONI today (2024 was Super by ONI but Strong by RONI). So task 4 should apply a
documented offset (~ +0.2 °C, up to ~+0.5 at the high end; 2000–2026 mean
ONI−RONI = +0.20) when converting RONI category probabilities into the ONI values
the regime classifier expects, especially near the 1.5 and 2.0 boundaries —
rather than treating the two indices as interchangeable.

## Note on the probabilistic side (task design)

This classifier is deliberately **deterministic** (label, not probability). The
probability lives in task 4: each Monte Carlo trial will draw a peak ONI (from
NOAA's distribution, RONI→ONI adjusted) and a 1-Dec level (from the Aug-5 proxy
distribution), classify the regime, then sample an outcome — with the ~10%
unexpected-crash residual layered on top. So task 2 needs no probabilistic
changes; it just needs to be correct and deterministic given inputs.
