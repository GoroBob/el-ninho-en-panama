# Panama Canal × El Niño Logistics Model

## Disclaimer
The projects contained in this repository are personal initiatives developed entirely in my individual capacity. All ideas, methodologies, analyses, and conclusions presented here are exclusively my own and do not represent, reflect, or relate in any way to the views, positions, or work of my employer or any other organization, institution, or third party. These projects are simulations and intellectual exercises intended for exploratory and educational purposes; their results do not imply certainty or constitute professional advice. You are welcome and encouraged to use, share, and build upon this work freely, with the understanding that you do so at your own discretion and responsibility. 

## Project Summary

Quantitative model of the 2026–2027 El Niño event's impact on Panama Canal capacity and global maritime logistics. The model traces a cascade from El Niño intensity (ONI index) through Lake Gatun levels, daily transit capacity, vessel rerouting, and ultimately freight rate increases. Three scenarios (Moderate, Strong, Super) are modeled quarterly from Q3 2026 through Q2 2028 across four major shipping routes.

**Headline outputs:**
- **Primary:** Incremental freight rate increase above Q1 2026 baseline
- **Secondary:** Total freight rate vs. Q1 2024 historical-normal baseline
- **Communicable:** Effective fleet capacity reduction in equivalent Panamax vessels

---

## Project status and roadmap

The project is structured in phases — scaffolding (done), layer-by-layer modeling, integration, dashboard, and report. We build each of the 5 modeling layers end-to-end (data → experiment → model → validate → document) before moving to the next. See [ROADMAP.md](ROADMAP.md) for the full plan and current status.

---

## Five-Layer Cascade

```
┌─────────────────────────────────────────────────────┐
│ Layer 1: ENSO → Lake Level                          │
│ ONI index (lagged) → Gatun Lake anomaly            │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ Layer 2: Lake → Capacity                            │
│ Lake level → Daily transits by vessel class        │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ Layer 3: Capacity → Rerouting                       │
│ Per-class thresholds → Rerouting decisions         │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ Layer 4: Rerouting → Fleet Capacity                 │
│ Ton-mile arithmetic → Panamax-equivalent reduction │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ Layer 5: Fleet → Freight Rates                      │
│ Elasticity model → Rate increase by route          │
└─────────────────────────────────────────────────────┘
```

---

## Scenarios

Three scenarios based on NOAA/WMO/IRI June 2026 forecasts. "Mild" is excluded due to negligible probability.

| Scenario | ONI Peak Range | Probability | Description |
|----------|----------------|-------------|-------------|
| Moderate | 1.0–1.5°C      | ~35%        | Moderate El Niño |
| Strong   | 1.5–2.0°C      | ~30%        | Strong El Niño |
| Super    | 2.0–3.0°C      | ~33%        | Super/Record El Niño |

---

## Routes Modeled

1. **Asia–US East Coast** — Baseline ~28 days via Canal; ~40 days via Cape of Good Hope
2. **US East Coast–Asia** — Baseline ~28 days via Canal; ~40 days via Cape of Good Hope
3. **Brazil East Coast–Asia** — Baseline ~32 days via Canal; ~48 days via Cape of Good Hope
4. **Europe–US West Coast** — Baseline ~26 days via Canal; ~36 days via Cape of Good Hope

---

## Baseline Strategy

- **Incremental baseline:** Q1 2026 (immediately pre-event)
- **Historical-normal baseline:** Q1 2024 (pre-2024 El Niño, for long-term comparison)
- **Forecast resolution:** Quarterly, Q3 2026 → Q2 2028 (8 quarters)

---

## Quick Start

### Prerequisites
- Python 3.11+
- Poetry 1.5+

### Installation

```bash
git clone <repo_url>
cd panama-elnino-model
poetry install
```

### Run the Dashboard

```bash
poetry run streamlit run dashboard/app.py
```

(Currently a placeholder; modeling logic will be added in phases.)

### Run Tests

```bash
poetry run pytest -v
```

### Code Quality

```bash
poetry run ruff check .
poetry run black --check .
poetry run black .  # Auto-format
```

---

## Repository Structure

```
panama-elnino-model/
├── src/panama_model/          # Main model package
│   ├── layers/                # Five-layer cascade
│   │   ├── enso_to_lake.py
│   │   ├── lake_to_capacity.py
│   │   ├── capacity_to_rerouting.py
│   │   ├── rerouting_to_fleet.py
│   │   └── fleet_to_rates.py
│   ├── scenarios.py           # Scenario definitions
│   ├── routes.py              # Route parameters
│   └── config.py              # Constants and baselines
├── dashboard/                 # Streamlit app
│   └── app.py
├── data/                      # Data directories
│   ├── raw/                   # External sources (not committed)
│   └── processed/             # Cleaned data (not committed)
├── docs/                      # Documentation
│   ├── methodology/           # Layer writeups
│   ├── sources/               # External source notes
│   ├── scenarios/             # Scenario specs
│   └── decisions/             # Decision records
├── notebooks/                 # Exploratory analysis
├── tests/                     # Unit tests
├── README.md
├── CLAUDE.md                  # AI agent guidance
├── pyproject.toml
└── .gitignore
```

---

## Project Status

**Current Phase:** Scaffolding & Planning

- ✅ Repository structure and Git initialized
- ✅ Poetry dependencies and tooling configured
- ✅ Placeholder layer stubs (raise `NotImplementedError`)
- ✅ Scenario and route definitions
- ✅ Documentation index
- ⏳ Layer calibration & implementation (pending 2024 event data)
- ⏳ Data pipeline (NOAA ONI, Canal Authority, freight indices)
- ⏳ Interactive dashboard visualizations
- ⏳ Containerization & deployment

---

## Key References

- **NOAA ONI Index:** https://origin.cpc.ncei.noaa.gov/products/analysis_monitoring/ensoyears.shtml
- **Panama Canal Authority:** Transit data, draft restrictions, operational statistics
- **Freight indices:** Drewry Shipping Consultants WCI, Freightos Baltic Index
- **2024 El Niño calibration:** Media, shipping reports, Canal Authority announcements

---

## Contributing

See CLAUDE.md for architectural principles, conventions, and layer implementation guidance.

---

## License

TBD
