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

### 3. Deterministic, Not Stochastic

- No random walks, no Monte Carlo (for now)
- Each layer produces a single output trajectory per scenario per quarter
- Uncertainty can be added later via sensitivity analysis or scenario branching

### 4. 2024 El Niño as Calibration Anchor

- All models **must** be calibrated against the 2024 El Niño event
- Use historical observed freight rates, transit capacity, and lake levels from 2024 as ground truth
- If a model cannot reproduce 2024, it is not yet ready

---

## Key Methodological Decisions

### Resolution & Timeline

- **Quarterly resolution** (not monthly): Matches available data granularity, avoids false precision
- **Forecast period:** Q3 2026 → Q2 2028 (8 quarters)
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
| 1: ENSO → Lake | Lagged regression (ONI → lake level) | 2024 event |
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

- Repository structure and Git initialization
- Poetry project configuration (`pyproject.toml`)
- `.gitignore` with Python, IDE, OS, and data artifact rules
- Five layer module stubs in `src/panama_model/layers/`
- Scenario definitions in `scenarios.py`
- Route definitions in `routes.py`
- Configuration constants in `config.py`
- Placeholder Streamlit dashboard in `dashboard/app.py`
- Documentation structure (`docs/methodology/`, `docs/sources/`, etc.)
- README.md and this file
- ROADMAP.md with phased plan and per-layer progress tracking

See ROADMAP.md at the repo root for the phased plan and per-layer progress. Keep ROADMAP.md in sync with reality — when a layer step is completed, check it off there.

### Pending ⏳

- **Layer calibration:** Implement `enso_to_lake.py`, `lake_to_capacity.py`, etc. (awaiting 2024 data)
- **Data pipeline:** Fetch and clean NOAA ONI, Canal Authority, freight data
- **Dashboard visualizations:** Time series, sensitivity analysis, route breakdowns
- **Test suite:** Unit tests for layer functions and integration tests
- **Containerization:** Docker setup for reproducible deployment
- **External documentation:** Detailed methodology write-ups in `docs/methodology/`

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

## Quick Reference: Key Functions to Implement

All functions below raise `NotImplementedError` and need implementation:

1. `layers/enso_to_lake.py::compute_lake_level_from_oni(oni_index, lag_quarters)`
2. `layers/lake_to_capacity.py::compute_daily_transits_from_lake_level(lake_level_anomaly)`
3. `layers/capacity_to_rerouting.py::compute_rerouting_flags(daily_transits_by_class)`
4. `layers/rerouting_to_fleet.py::compute_fleet_capacity_reduction(rerouting_flags, period)`
5. `layers/fleet_to_rates.py::compute_freight_rate_increase(fleet_capacity_reduction, route)`

Each function has a TODO list in its module docstring.

---

## How to Update This File

This is a **living document**. Update it whenever:
- A new methodological decision is made
- Architecture changes
- New conventions are adopted
- Current state of the project changes

Always keep the "Current State" section fresh so other agents can assess what's built and what's pending.
