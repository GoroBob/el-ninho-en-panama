# Layer 1 data review — ENSO vs Gatún dry-season minima

**Purpose:** surface the data before choosing a Layer 1 model structure. **No
models were fit and no regressions were run here** — the one "predicted" column
in `layer1_linear_residuals.csv` reuses the *already-fitted* linear coefficients
arithmetically. Built by `python -m panama_model.data.build_layer1_diagnostics`.
Outputs live in `data/processed/diagnostics/` (git-ignored; regenerate on demand).

Convention: "dry season of year Y" = **Dec(Y-1) → Apr(Y)**; `peak_oni`/`peak_mei`
= peak over **May(Y-1) → Apr(Y)**; ENSO category = NOAA El Niño peak-ONI bins
(Neutral <0.5 | Weak 0.5–0.9 | Moderate 1.0–1.4 | Strong 1.5–1.9 | Super ≥2.0).

---

## ⚠️ Data that is missing / unavailable (not invented)

| Field / range | Status |
|---|---|
| **`prior_year_wet_season_rainfall_mm`** | **Entirely unavailable.** We hold only ACP *lake-level* data, not rainfall-gauge data. Column is present but **blank (NaN) for all 61 rows.** Acquiring May–Nov watershed rainfall needs the ACP Hydrometeorology Division gauge network (not published as bulk CSV). |
| **`peak_mei`** (MEI.v2) | Available **1979→present only** (NOAA PSL MEI.v2 does not exist before 1979). Blank for **14 dry-season years: 1965–1978.** Present for the other 47. |
| **`prior_year_end_level_ft`** (Dec-1 of prior year) | NA for **1965** (record starts 1965-01-01, so Dec-1964 is absent) and **2003** (Dec-1-2002 fell in a sensor-dropout stretch that we cleaned to missing). |
| **Daily lake record before 1965** | Not available — the ACP series begins **1965-01-01**. (Daily data 1965–1978 *is* present, so the pre-1979 concern does not apply to lake levels.) |
| **1965 dry season** | Partial — Dec-1964 missing, so its minimum is over Jan–Apr 1965 only. |

---

## a. How many years, and any exclusions?

**61 rows, dry-season years 1965–2025** — every year is present (none dropped).
Two partial-data flags: **1965** (no December; no prior-year-end level) and
**2003** (no prior-year-end level). `peak_mei` is blank for 1965–1978 as above.

## b. Confidence of the bucket summaries (sample sizes)

| Category | n | mean min (ft) | worst (ft) | confidence |
|---|---|---|---|---|
| Neutral | 36 | 84.23 | 81.51 | OK count, but **see caveat** |
| Weak | 10 | 83.48 | 80.51 | moderate |
| Moderate | 6 | 84.08 | 83.04 | **low (n=6)** |
| **Strong** | **4** | 83.36 | 83.15 | **very low (<5)** |
| Super | 5 | 80.33 | 78.55 | **low (n=5)** |

- **Buckets with < 5 events: Strong (n=4).** Super (5) and Moderate (6) are only
  marginally above and should also be treated as small-sample.
- **Major caveat on "Neutral" (n=36):** with a peak-ONI basis, this bucket
  **conflates genuinely-neutral years *and* all La Niña (cool) years.** La Niña
  years tend to run *wetter / higher*, so the Neutral bucket mixes protective
  cool years with true neutrals — its distribution is not a clean "no-ENSO"
  baseline. Splitting out La Niña would sharpen every comparison.
- Net: only the **Super** bucket has both a clear signal (mean 80.3 ft, worst
  78.6 ft) and enough events to be suggestive; the El Niño middle (Weak/Mod/Strong)
  is thin and, surprisingly, **not much below the Neutral bucket.**

## c. Linear residuals by ENSO category (actual − predicted, ft)

Negative residual ⇒ the current linear model **predicts the level too high**
(over-optimistic / under-states severity).

| Category | n | mean residual | std |
|---|---|---|---|
| Neutral | 36 | +0.26 | 1.11 |
| Weak | 10 | +0.06 | 1.91 |
| Moderate | 6 | +1.03 | 0.60 |
| Strong | 4 | +0.75 | 0.35 |
| **Super** | 5 | **−1.85** | **1.69** |

**Yes — the model is systematically biased for Super events**, over-predicting
the level by ~1.9 ft on average (it misses the crash). For **Moderate/Strong**
the residuals are *positive* — those events were *milder* than the linear slope
expects (the model predicts lower than reality). Read together, this is the
signature of a **nonlinear / threshold** relationship: ONI barely moves the lake
across the weak–strong range, but **Super events break through** into a much
lower regime. A single straight line cannot capture both ends — strong evidence
*against* keeping the plain linear monthly-mean structure for canal-relevant lows.

## d. "ENSO + something else" — worse than ENSO alone predicts

Most-negative residuals (actual far below predicted):

| Year | Cat | peak ONI | min (ft) | predicted (ft) | residual | starting level Dec-1 prior |
|---|---|---|---|---|---|---|
| 1998 | Super | 2.40 | 78.55 | 82.11 | −3.56 | 84.11 |
| 2016 | Super | 2.75 | 78.61 | 81.85 | −3.24 | 84.11 |
| 2020 | **Weak** | 0.66 | 80.51 | 83.42 | −2.91 | **82.70** |
| 2019 | **Weak** | 0.97 | 80.73 | 83.19 | −2.46 | 88.47 |
| 2014 | **Neutral** | 0.15 | 81.52 | 83.80 | −2.28 | 85.89 |
| 2024 | Super | 2.06 | 80.17 | 82.37 | −2.20 | **81.81** |

Proposed "something else" per case:
- **2020 (Weak) & 2024 (Super):** *multi-year drought carryover.* Both started
  the dry season already depleted (Dec-1 prior = 82.7 and **81.8 ft** — the
  lowest starting conditions in the record), because the *previous* year was dry
  (2019, and 2023 respectively). The deficit compounds. `prior_year_end_level_ft`
  is the variable that would capture this.
- **2024 (Super):** also the documented **2023 Amazon drought** co-driver and
  **post-2016-expansion water demand** (more water drawn per year than pre-2016).
- **2019 (Weak):** started *high* (88.5 ft) yet still crashed to 80.7 — points to
  an **exceptionally dry wet season** (2018) and/or elevated demand, *not* ENSO.
  This is precisely the field we are missing (`prior_year_wet_season_rainfall_mm`).
- **2014 (Neutral):** a developing-warm precursor to 2015-16; modest start eroded
  by a dry wet season — again a rainfall variable we can't yet see.
- **1998 & 2016 (Super):** even relative to *Super*, these overshot — the two
  strongest events in the record, suggesting a **nonlinear** intensification at
  the high end rather than a separate driver.

**Takeaway:** the two highest-leverage missing variables are **prior-year wet-season
rainfall** and a **starting-condition / carryover** term. The latter we already
have (`prior_year_end_level_ft`); the former requires ACP gauge data.

## e. Strong El Niños that were *not* bad — what protects the lake

Strong/Super events with the mildest minima (largest positive residuals):

| Year | Cat | peak ONI | min (ft) | starting level Dec-1 prior |
|---|---|---|---|---|
| 1966 | Strong | 1.98 | 83.63 | (1965 missing) |
| 1988 | Strong | 1.70 | 83.47 | 86.x |
| 1992 | Strong | 1.71 | 83.19 | 86.0 |
| 2010 | Strong | 1.56 | 83.15 | 86.x |
| **1973** | **Super** | 2.12 | **82.71** | **86.12** |
| 1983 | Super | 2.23 | 81.61 | 86.42 |

- **1973 is the standout:** a *Super* El Niño whose dry-season minimum stayed
  **above 82 ft** (never entered the drought list). It began from a **high
  starting level (86.1 ft)** — i.e., a wet/healthy prior year buffered the event.
- All the "mild Strong" events (1966/1988/1992/2010) likewise started near full
  pool (~86 ft) and pre-date the 2016 expansion (lower water demand).
- **Protective factors implied:** (1) a **high starting level** going into the
  dry season (full reservoir = buffer), (2) **lower historical water demand**
  (pre-2016), and (3) ENSO strength alone is a poor guide — *starting condition*
  appears to matter at least as much as peak ONI.

## Recovery (from `drought_recovery_profiles.csv`) — does La Niña help?

10 dry-season minima fell below 82 ft. Recovery speed tracks the *following*
year's ENSO state:
- **Fast** when a La Niña follows: **2020** (→ La Niña-Mod) recovered to 84 ft in
  **78 days**; 1998 (→ La Niña-Strong) in 116 days.
- **Slow / stalled** when no La Niña follows: **2019** (→ Weak, no La Niña) took
  **245 days** to 84 ft and 509 to 86; **2023** (→ *Super*) effectively did not
  recover (446 days; wet-season peak only 81.9 ft) because the 2023-24 El Niño
  hit. **2024** (→ Neutral) still recovered fast (87 days), helped by good rains
  and active ACP management.
- Tentative read: **La Niña the following year aids recovery; a back-to-back
  El Niño prevents it** (the 2023→2024 compound). Sample is small (10 events).

---

## Bottom line for the modeling decision (data only — no model built)

1. The damage is **concentrated in Super events** and is **threshold-like**, not
   linear — the linear monthly-mean model over-predicts levels for Super (−1.85 ft)
   and under-predicts severity nowhere it matters. → favors a **nonlinear /
   threshold** or **regime** structure over a single line.
2. **Starting condition / multi-year carryover** (`prior_year_end_level_ft`) is a
   strong candidate predictor — the worst events started depleted (2020, 2024),
   the mildest started full (1973). → favors adding a **starting-level term**.
3. **Wet-season rainfall** is likely the biggest missing lever (explains the
   Weak/Neutral surprises 2019/2014) but **requires ACP gauge data we don't have.**
4. Bucket sample sizes are small (Strong n=4; Super n=5; Moderate n=6) and the
   **Neutral bucket conflates La Niña** — interpret all bucket stats cautiously.
