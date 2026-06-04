# CLAUDE.md: Technical Guidance for AI Agents

## Project Purpose

Quantitative model of the 2026–2027 El Niño event's impact on Panama Canal capacity and global maritime logistics. The model traces a five-layer cascade from El Niño intensity (ONI index) through Lake Gatun levels, daily transit capacity, vessel rerouting decisions, and ultimately freight rate increases. The output is a scenario-based analysis (three scenarios: Moderate ~35%, Strong ~30%, Super ~33%) with quarterly resolution from Q3 2026 through Q2 2028, across four major shipping routes.

**Not a real-time tracker, trading signal, or general shipping model.** This is an illustrative quantitative model for understanding the nexus between climate (El Niño) and supply-chain economics (maritime logistics).

---

## Architectural Principles

### 1. Layered, Modular Design

- **Five independent layers**, each with clear input/output contracts
- Layers do **not** depend on each other (no backwards dependencies)
- Each layer is a separate Python module in `src/panama_model/layers/`
- All layer functions raise `NotImplementedError` until implemented

### 2. Transparency Over Sophistication

- **No LLM agents, no black-box ML models**
- All modeling choices are human-made and documented
- Favor regression, lookup tables, and elasticity models over neural networks
- Every equation and assumption must be explainable to a shipping economist

### 3. Probabilistic where the science demands it (revised in Layer 1 v2)

- **Layer 1 (v2) is Monte Carlo / probabilistic.** The dry-season minimum is driven
  by an interaction (starting condition × ENSO) with a threshold-like response, so
  Layer 1 samples a distribution of starting levels and ENSO peaks and reports a
  *distribution* of outcomes (and a residual unexpected-crash probability), not a
  single trajectory. See `docs/decisions/ADR-007-layer1-v1-to-v2-regime-engine.md`.
- **Layers 2–5 remain deterministic for now** — a single output per scenario; add
  stochasticity later only where it's defensible.
- **Still no black-box ML.** Layer 1 v2 uses transparent regime rules + historical
  *analog* sampling + a documented management response — every step is explainable
  to a shipping economist. (The original "no Monte Carlo" rule was relaxed here
  because a point estimate materially understated the tail risk.)

### 4. 2024 El Niño as Calibration Anchor

- All models **must** be calibrated against the 2024 El Niño event
- Use historical observed freight rates, transit capacity, and lake levels from 2024 as ground truth
- If a model cannot reproduce 2024, it is not yet ready

---

## Key Methodological Decisions

### Resolution & Timeline

- **Quarterly resolution** (not monthly) for the **cascade output**: matches data granularity, avoids false precision
- **Exception — Layer 1 v2** runs at **daily resolution within the dry season** (Dec–Apr) and reports a **dry-season-minimum distribution per dry season** (2026-27, 2027-28), because the canal-critical quantity is the seasonal *minimum*, not a quarterly mean. This still maps onto the forecast window below.
- **Forecast period:** Q3 2026 → Q2 2028 — i.e., the **2026-27 and 2027-28 dry seasons** (the two horizons Layer 1 forecasts)
- **Baseline strategy:**
  - *Incremental baseline:* Q1 2026 (immediately pre-event)
  - *Historical-normal baseline:* Q1 2024 (pre-2024 El Niño, for long-term comparison)

### Scope

- **Canal impact only** — Do not mix in Red Sea disruptions, general market noise, or other geopolitical events
- **Four routes only** — See `routes.py` for the canonical list
- **Three scenarios only** — Moderate, Strong, Super. "Mild" is excluded per NOAA/WMO/IRI June 2026 guidance

### Modeling Choices (per layer)

| Layer | Method | Calibration |
|-------|--------|-------------|
| 1: ENSO → Lake | **Regime engine v2** — (Dec-1 start × peak ONI) → regime → analog trajectory + ACP management response, run as a Monte Carlo two-horizon forecast | R3 events 1998/2016/2020/2024 (leave-one-out) |
| 2: Lake → Capacity | Deterministic lookup (Panama Canal Authority rules) | Operational data |
| 3: Capacity → Rerouting | Per-vessel-class threshold rules | Operator behavior 2024 |
| 4: Rerouting → Fleet | Ton-mile arithmetic | Baseline fleet capacity |
| 5: Fleet → Rates | Elasticity-based freight model | 2024 rate spikes |

---

## How to Add a New Layer

1. Create a new file `src/panama_model/layers/{layer_name}.py`
2. Include a module docstring describing the layer's role in the cascade
3. Include `# TODO:` comments listing what needs implementation
4. Implement a function stub that raises `NotImplementedError` with guidance
5. Document expected input/output contract in the docstring
6. Update `src/panama_model/layers/_README.md` to describe the new layer
7. Add a corresponding section to `docs/methodology/`

---

## How to Add a New Scenario

1. Edit `src/panama_model/scenarios.py`
2. Add a new `Scenario` dataclass instance with ONI ranges and probability
3. Append to `ALL_SCENARIOS` list
4. Update `docs/scenarios/` with a markdown file describing the new scenario's assumptions
5. Update the scenario table in `README.md`

---

## Data Sources Expected

- **NOAA ONI Index:** https://origin.cpc.ncei.noaa.gov/products/analysis_monitoring/ensoyears.shtml
- **Panama Canal Authority:** Transit counts, draft restrictions, operating rules (public reports + FOIA if needed)
- **Freight Indices:** Drewry Shipping WCI, Freightos Baltic Index, Sea-Intelligence Alliance
- **2024 El Niño data:** News archives, shipping reports, economic data (calibration anchor)

---

## What This Project Is NOT

- ❌ A real-time tracker or dashboard (it is illustrative)
- ❌ A trading signal (use at your own risk)
- ❌ A general shipping/logistics model (very specific to Panama Canal + El Niño nexus)
- ❌ A climate model (we consume ONI forecasts, do not produce them)
- ❌ A forecasting model (we model scenarios, not predict which will occur)

---

## Conventions

### Code Style

- **Line length:** 100 characters (enforced by `ruff` and `black`)
- **Linter:** `ruff` (strict mode) — run with `poetry run ruff check .`
- **Formatter:** `black` — run with `poetry run black .`
- **Type hints:** Encouraged but not strict; all public functions should have type hints
- **Docstrings:** All public functions and modules must have docstrings (Google style preferred)

### Python Version

- **Minimum:** Python 3.11
- **Testing environment:** Python 3.11, 3.12

### File Naming

- Layer modules: `{layer_direction}.py` (e.g., `enso_to_lake.py`)
- Data files: `.csv` or `.xlsx` in `data/raw/` or `data/processed/`
- Documentation: Markdown (`.md`) in `docs/*/`

### Commit Messages

- Format: `{type}: {brief description}`
- Types: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`
- Example: `feat: implement Layer 2 lookup table` or `docs: add methodology for Layer 1`

---

## Current State

### Built ✅

- Repository structure, Git, Poetry config, `.gitignore`, tooling (ruff/black/pytest)
- Route definitions (`routes.py`), config constants (`config.py`)
- Scenario definitions in the `scenarios/` package (`scenarios/__init__.py`)
- Placeholder Streamlit dashboard, documentation structure, README/ROADMAP
- **Layer 1 — fully rebuilt (v2 regime engine):**
  - Data pipeline: NOAA ONI + RONI, official ACP daily Gatún history (1965→present),
    MEI v2, NOAA ENSO forecast snapshot, ACP projection snapshot
    (`data/fetch_oni.py`, `data/fetch_gatun.py`, `data/build_layer1_diagnostics.py`)
  - Regime classifier (`layers/regimes.py`) + labeled history
  - Analog trajectory sampler + ACP management response (`layers/trajectory.py`)
  - Monte Carlo two-horizon scenario engine (`scenarios/dry_season.py`)
  - Notebooks, methodology + findings docs, and tests
    (`tests/test_regimes.py`, `test_trajectory.py`, `test_scenarios.py`)
  - **v1 linear model (`layers/enso_to_lake.py`) deprecated** (kept for reference) tracking

See ROADMAP.md at the repo root for the phased plan and per-layer progress. Keep ROADMAP.md in sync with reality — when a layer step is completed, check it off there.

### Pending ⏳

- **Layers 2–5:** still stubs — `lake_to_capacity.py`, `capacity_to_rerouting.py`,
  `rerouting_to_fleet.py`, `fleet_to_rates.py` (Layer 2 consumes Layer 1's
  dry-season-minimum distribution; the "implied transit-day reduction" is a
  placeholder awaiting Layer 2/3)
- **Layer 1 v2 data gaps:** no watershed rainfall data (the unexpected-crash
  residual stands in); small R2/R3 analog pools; RONI→ONI offset is approximate
- **Integration:** wire Layers 1–5 into one cascade pipeline
- **Dashboard visualizations:** time series, sensitivity, route breakdowns
- **Test suite:** Layer 1 covered; Layers 2–5 + integration tests pending
- **Containerization:** Docker setup for reproducible deployment

---

## Working rhythm

Work proceeds layer-by-layer, end-to-end. For each of the 5 layers, complete the full loop before moving on:

1. **Collect data** — pull source data into `data/raw/`
2. **Document sources** — write markdown notes in `docs/sources/` (where it came from, columns, gotchas, license)
3. **Explore** — notebook in `notebooks/` to inspect, plot, sanity-check relationships
4. **Implement** — the layer function in `src/panama_model/layers/`
5. **Validate** — check against the 2024 El Niño event where possible
6. **Document methodology** — write the layer explanation in `docs/methodology/`

Methodology and source documents are produced as part of each layer's loop, not as a separate upfront documentation phase. Update ROADMAP.md after each completed step.

---

## Quick Reference: Key Functions

**Layer 1 — DONE (v2 regime engine).** Entry points:

- `layers/regimes.py::classify_regime(prior_dec1_level_ft, peak_oni)` → R1–R4
- `layers/trajectory.py::sample_trajectory(...)` + `apply_management_response(...)`
- `scenarios/dry_season.py::run_scenarios(horizon, starting_level_distribution, enso_probability_distribution, ...)` → two-horizon forecast
- `layers/enso_to_lake.py` — **v1, DEPRECATED** (kept for reference; do not use)

**Layers 2–5 — still stubs** (raise `NotImplementedError`; TODO list in each docstring):

1. `layers/lake_to_capacity.py::compute_daily_transits_from_lake_level(lake_level_anomaly)`
2. `layers/capacity_to_rerouting.py::compute_rerouting_flags(daily_transits_by_class)`
3. `layers/rerouting_to_fleet.py::compute_fleet_capacity_reduction(rerouting_flags, period)`
4. `layers/fleet_to_rates.py::compute_freight_rate_increase(fleet_capacity_reduction, route)`

Layer 1's handoff to Layer 2 is the **dry-season-minimum distribution** (plus a
provisional, placeholder "implied transit-day reduction" that Layer 2/3 replaces).

---

## How to Update This File

This is a **living document**. Update it whenever:
- A new methodological decision is made
- Architecture changes
- New conventions are adopted
- Current state of the project changes

Always keep the "Current State" section fresh so other agents can assess what's built and what's pending.
