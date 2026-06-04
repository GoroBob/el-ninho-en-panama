# Project Roadmap

This document is the single source of truth for project plan and progress. Update it whenever a step is completed or a decision is made.

## Big picture

The project models the impact of the 2026–2027 El Niño event on Panama Canal capacity and global maritime logistics, through a 5-layer causal cascade:
Layer 1: ENSO intensity        → Gatun Lake level
Layer 2: Gatun Lake level      → Canal capacity (draft + daily transits)
Layer 3: Canal capacity        → Ship rerouting decisions
Layer 4: Rerouting             → Effective fleet capacity reduction
Layer 5: Capacity tightening   → Freight rate change

The 2024 El Niño event is the calibration anchor for every layer where possible.

## Phases

### Phase 0 — Scaffolding ✅
Repository structure, tooling (Poetry, ruff, black), documentation skeleton, placeholder modules.
- [x] Complete

### Phase 1 & 2 — Layer-by-layer build (combined)

We do not separate "gather all data" from "build all models," and we do not write all the methodology documents upfront. Each layer is built end-to-end before moving to the next. The loop for every layer is:

1. **Collect data** — pull source data into `data/raw/`
2. **Document sources** — write a markdown note in `docs/sources/` per source (where it came from, columns, gotchas, license)
3. **Explore** — notebook in `notebooks/` to inspect, plot, sanity-check relationships
4. **Model** — implement the layer function in `src/panama_model/layers/`
5. **Validate** — check against the 2024 event where data allows
6. **Document methodology** — write up the layer in `docs/methodology/`

Layers are done in causal order: 1 → 2 → 3 → 4 → 5.

#### Layer 1 — ENSO → Gatun Lake level
Approach: lagged regression of ONI index against lake level anomaly (~2–3 month lag expected).
Key data sources expected: NOAA ONI index, Panama Canal Authority lake level history.
- [x] Data collected (NOAA ONI)
- [x] Data collected (Gatun Lake levels) — **official ACP daily history, 1965→present**
- [x] Sources documented
- [x] Exploratory notebook complete (ONI vs lake level relationship visible?)
- [x] Model implemented
- [x] Validated against 2024
- [x] Methodology written up

**Layer 1 notes (built 2026-06-04; refit on full ACP data same day):**
- **ONI:** fetched 1950→present (916 seasons) via `python -m panama_model.data.fetch_oni`.
- **Gatun Lake — GAP CLOSED.** Found the official ACP downloadable CSV (daily,
  1965→present). `python -m panama_model.data.fetch_gatun` downloads + cleans it
  (727 monthly means, deseasonalised vs a 1991–2020 climatology). The earlier
  curated 8-point set (`build_gatun.py`) is now an offline fallback only.
- **Model:** lagged linear regression, lag = 2 months (confirmed on full record),
  slope **−0.229 m/°C**, intercept +0.045 m, **r² = 0.19**, p = 8e-35, n = 727.
  The relationship is highly significant but **weak**.
- **2024 validation:** full-record RMSE = 1.34 ft; 2024-only RMSE = 2.05 ft.
- **⚠️ Key caveat / follow-up:** the monthly-mean linear model **understates the
  dry-season minima** that actually trigger draft restrictions (projects ~82 ft
  troughs vs ~78 ft observed in 1998/2016). Candidate Layer-1 v2: model the
  dry-season *minimum* vs peak ONI (steeper, r² ≈ 0.28) and/or a nonlinear term.
  Decision pending — see methodology doc limitations.

#### Layer 2 — Lake level → Canal capacity
Approach: piecewise/lookup function from operational rules (draft restriction by lake level → daily transits).
Key data sources expected: Panama Canal Authority operational rules, historical daily transit counts, 2024 restriction timeline.
- [ ] Data collected (operational rules)
- [ ] Data collected (historical transits)
- [ ] Sources documented
- [ ] Exploratory notebook complete
- [ ] Model implemented
- [ ] Validated against 2024
- [ ] Methodology written up

#### Layer 3 — Capacity → Rerouting
Approach: per-vessel-class threshold decision rule. If allowed draft < vessel requirement → reroute.
Key data sources expected: vessel class breakdown of canal traffic, alternative route distances (Cape Horn, Suez).
- [ ] Data collected (vessel class mix)
- [ ] Data collected (alternative route distances/times)
- [ ] Sources documented
- [ ] Exploratory notebook complete
- [ ] Model implemented
- [ ] Validated against 2024
- [ ] Methodology written up

#### Layer 4 — Rerouting → Fleet capacity reduction
Approach: deterministic ton-mile arithmetic. Compute extra days × ship count → equivalent vessels removed from world fleet.
Key data sources expected: world fleet size by vessel class (UNCTAD), route trade volumes.
- [ ] Data collected (world fleet)
- [ ] Data collected (route volumes)
- [ ] Sources documented
- [ ] Exploratory notebook complete
- [ ] Model implemented
- [ ] Validated against 2024
- [ ] Methodology written up

#### Layer 5 — Capacity tightening → Freight rate
Approach: elasticity-based model, calibrated to 2024 (we know 2024 capacity drop and 2024 rate spike, back-solve elasticity, apply to new scenarios).
Key data sources expected: Drewry WCI / Freightos Baltic Index / SCFI historical freight rates, especially through the 2024 event.
- [ ] Data collected (freight rate indices)
- [ ] Sources documented
- [ ] Exploratory notebook complete
- [ ] Elasticity calibrated to 2024
- [ ] Model implemented
- [ ] Validated against 2024
- [ ] Methodology written up

### Phase 3 — Integration
Wire all 5 layers into a single pipeline. Input: scenario (Moderate / Strong / Super). Output: quarterly freight rate change per route + equivalent vessels removed, Q3 2026 → Q2 2028.
- [ ] Pipeline implemented
- [ ] Three scenarios run end-to-end
- [ ] Results sanity-checked

### Phase 4 — Dashboard
Streamlit dashboard with scenario selector, four route panels, quarterly evolution chart, headline numbers (incremental freight rate vs Q1 2026, total vs Q1 2024, equivalent vessels removed).
- [ ] Layout and navigation
- [ ] Scenario selector wired to model
- [ ] Quarterly evolution chart
- [ ] Headline numbers panel
- [ ] Route detail panels

### Phase 5 — Written report
Document that walks through the methodology, scenarios, and findings. Pulls narrative from `docs/methodology/`, numbers from the model, charts from the dashboard.
- [ ] Outline
- [ ] Draft
- [ ] Final

### Phase 6 — Deployment (later)
Containerization and cloud deployment.
- [ ] Dockerfile
- [ ] Cloud deployment

## Scenarios

| Scenario   | Probability (June 2026) | ONI peak       | Analogue event       |
|------------|-------------------------|----------------|----------------------|
| Moderate   | ~35%                    | +1.0 to +1.5°C | 2018–19              |
| Strong     | ~30%                    | +1.5 to +2.0°C | 2015–16              |
| Super      | ~33%                    | +2.0°C or above| 1997–98 (or beyond)  |

A "Mild" scenario is intentionally excluded — June 2026 NOAA / WMO / IRI forecasts assign it negligible probability.

## Routes modeled

- Asia → US East Coast (primary)
- US East Coast → Asia
- Brazil East Coast → Asia
- Europe → US West Coast

## Baselines

- **Q1 2026** — current-reality baseline. Used for the headline "incremental impact of El Niño on top of today's market."
- **Q1 2024** — historical-normal baseline. Used as secondary reference.

## Working principles

- Transparency over sophistication. No LLM agents inside the model. No black-box ML where a regression or lookup is defensible.
- 2024 is the calibration anchor for every layer where applicable.
- Canal impact only — do not blend in unrelated disruptions (Red Sea, etc.).
- Quarterly resolution. Not monthly — the data does not support that precision.
- Documentation is produced *alongside* each layer, not as a separate upfront task.
- When in doubt, document the assumption and move on.

## Decision log

Significant methodology decisions are recorded as short ADR-style files in `docs/decisions/`. Foundational decisions made during planning:
- Quarterly (not monthly) resolution
- Dual baseline (Q1 2026 incremental + Q1 2024 historical-normal)
- Three scenarios; no "Mild"
- Canal impact only, isolated from other disruptions
- Elasticity-based freight rate model calibrated to 2024
