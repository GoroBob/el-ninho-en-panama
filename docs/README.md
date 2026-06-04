# Documentation Index

## Overview

This directory contains technical documentation, methodology notes, source references, and architecture decisions for the Panama Canal × El Niño impact model.

---

## Subdirectories

### `methodology/`

Detailed write-ups of each modeling layer's logic, equations, assumptions, and calibration approach.

**Expected files:**
- `layer_1_enso_to_lake.md` — Regression model from ONI to Gatun Lake level
- `layer_2_lake_to_capacity.md` — Lookup table from lake level to daily transits
- `layer_3_capacity_to_rerouting.md` — Threshold decision rules per vessel class
- `layer_4_rerouting_to_fleet.md` — Ton-mile aggregation and fleet calibration
- `layer_5_fleet_to_rates.md` — Elasticity model from capacity to freight rates

Each methodology file should include:
- Problem statement
- Input/output definitions
- Equations or pseudocode
- Data sources
- Calibration notes (especially reference to 2024 event)
- Uncertainty / sensitivity considerations

---

### `sources/`

Raw notes, excerpts, and references captured from external sources (papers, news, government reports, shipping data).

**Expected files:**
- `noaa_oni_index.md` — Notes on ONI definition, access, historical values
- `panama_canal_authority.md` — Captured data and rules from PCA public reports
- `drewry_freightos_wci.md` — Freight index methodology and recent trends
- `2024_elnino_event_notes.md` — Summaries of media and industry reports from 2024
- `shipping_economics.md` — References to elasticity studies and shipping cost models

Each source file should include:
- URL or reference citation
- Date accessed
- Key excerpt or summary
- Relevance to the model
- Any caveats or limitations

---

### `scenarios/`

Formal specifications of the three scenarios (Moderate, Strong, Super), including:
- ONI peak range definitions
- Associated draft restrictions and transit assumptions
- Rate elasticity multipliers per route
- Probability and narrative justification

**Expected files:**
- `scenario_moderate.md` — Moderate El Niño (ONI 1.0–1.5)
- `scenario_strong.md` — Strong El Niño (ONI 1.5–2.0)
- `scenario_super.md` — Super/Record El Niño (ONI 2.0–3.0)

Each scenario file should include:
- Definition of ONI range and 2024 comparison
- Quarterly Lake level impact trajectory
- Transit capacity path per vessel class
- Route-specific rate implications
- Rationale and uncertainty bounds

---

### `decisions/`

Architecture Decision Records (ADRs) in lightweight markdown format.

**Format:**
```
# ADR-{number}: {Title}

**Status:** Accepted | Pending | Superseded

**Context:** Why this decision was needed

**Decision:** What was decided

**Rationale:** Why this decision was made

**Implications:** Consequences and trade-offs

**Related:** Links to related ADRs or docs
```

**Expected records:**
- `ADR-001: Five-layer cascade architecture`
- `ADR-002: Quarterly resolution (not monthly)`
- `ADR-003: Dual baseline strategy (Q1 2026 incremental + Q1 2024 historical)`
- `ADR-004: Three scenarios only; exclude "Mild"`
- `ADR-005: Deterministic model (no stochastic or ML)`
- `ADR-006: 2024 calibration anchor`

---

## How to Update This

1. **Add methodology:** Write a layer writeup with equations and calibration notes
2. **Capture sources:** When referencing external data/papers, create a source file with the excerpt and URL
3. **Record decisions:** When making architectural or methodological choices, create an ADR
4. **Link back:** Reference these docs in code comments, CLAUDE.md, and README.md

---

## Useful References

- **Model overview:** See [CLAUDE.md](../CLAUDE.md) for architectural principles
- **Project status:** See [README.md](../README.md) for current phase and next steps
- **Layer stubs:** See `src/panama_model/layers/` for function signatures and TODO lists
