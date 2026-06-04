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

#### Layer 1 — ENSO → Gatun Lake level ✅ (rebuilt as v2 regime engine)
Approach (v2): a **regime-based Monte Carlo scenario engine**. The dry-season
minimum is driven by the interaction of starting condition (Dec-1 prior-year lake
level) and ENSO peak (peak ONI), with a threshold-like response. We classify into
four regimes (R1–R4), sample a daily trajectory from historical **analogs**, apply
an ACP **management response**, and run it as a Monte Carlo over the starting-level
and ENSO distributions to produce a two-horizon (2026-27, 2027-28) forecast.
- [x] Data collected (NOAA ONI + RONI; official ACP daily Gatún history 1965→present; MEI v2; NOAA ENSO + ACP projection snapshots)
- [x] Sources documented (`docs/sources/01`–`05`)
- [x] Exploratory + scenario notebooks complete
- [x] Model implemented (v2 regime engine)
- [x] Validated (leave-one-out vs R3 events 1998/2016/2020/2024, RMSE ≤ 1.05 ft)
- [x] Methodology / findings written up

**Layer 1 v2 — built 2026-06-04 (4-task rebuild). See `docs/decisions/ADR-007-layer1-v1-to-v2-regime-engine.md`.**
- **Regime classifier** (`layers/regimes.py`): R1 Routine (n=49), R2 Stressed-but-
  buffered (n=6), R3 Compounded-crash (n=4: 1998/2016/2020/2024), R4 Depleted-
  routine (n=0, unobserved → documented fallback). Low-start cut = 84.5 ft.
- **Trajectory + management** (`layers/trajectory.py`): analog sampling +
  piecewise ACP defense with a hard 78 ft floor; LOO RMSE ≤ 1.05 ft.
- **Scenario engine** (`scenarios/dry_season.py`): Monte Carlo two-horizon forecast.
- **Headline forecast:** 2026-27 most likely bottoms ~82.6 ft (P(<79) ~1.3%, **no R3**
  this year — the start is too high); 2027-28 carries the **compound, bimodal**
  crash risk (P(severe) 0.5% → ~13% if 2026-27 is bad). See
  `docs/findings/layer1_v2_scenarios.md`.
- **v1 (lagged linear regression, `layers/enso_to_lake.py`) is DEPRECATED** — kept
  for reference only; it materially understated the tails (the reason for v2).
- **Known gaps:** no watershed rainfall data; small R2/R3 analog pools; RONI→ONI
  offset is approximate; residual unexpected-crash probability (~10%).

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

Significant methodology decisions are recorded as short ADR-style files in `docs/decisions/`.

Foundational decisions made during planning (not yet split into individual ADR files):
- Quarterly (not monthly) resolution for the cascade output
- Dual baseline (Q1 2026 incremental + Q1 2024 historical-normal)
- Three scenarios; no "Mild"
- Canal impact only, isolated from other disruptions
- Elasticity-based freight rate model calibrated to 2024

Recorded ADRs:
- [ADR-007 — Layer 1 v1 → v2 (lagged regression → regime engine)](docs/decisions/ADR-007-layer1-v1-to-v2-regime-engine.md)
  - Includes the sub-decisions: starting-condition × ENSO **regime** structure;
    R3 low-start cut revised 84.0 → 84.5; **Monte Carlo** for Layer 1 (relaxing the
    original deterministic principle); 78 ft treated as an **ACP-defended floor**.
