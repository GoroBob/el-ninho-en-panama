# Model Layers

## Five-Layer Cascade Architecture

The model decomposes the El Niño → freight rate impact into five deterministic layers:

### Layer 1: ENSO → Lake Level (`enso_to_lake.py`)

**Input:** ONI (Oceanic Niño Index) time series
**Output:** Gatun Lake level anomaly (meters) relative to Q1 2026 baseline
**Method:** Lagged regression calibrated to 2024 El Niño event

### Layer 2: Lake → Capacity (`lake_to_capacity.py`)

**Input:** Lake level anomaly
**Output:** Daily transit capacity by vessel class
**Method:** Deterministic lookup table from Panama Canal Authority operational rules

### Layer 3: Capacity → Rerouting (`capacity_to_rerouting.py`)

**Input:** Daily transit capacity by vessel class
**Output:** Boolean rerouting flags (yes/no per class)
**Method:** Per-class threshold decision rules capturing operator behavior

### Layer 4: Rerouting → Fleet (`rerouting_to_fleet.py`)

**Input:** Rerouting flags, vessel/route parameters
**Output:** Effective fleet capacity reduction (Panamax-equivalent vessels)
**Method:** Ton-mile aggregation and fleet calibration

### Layer 5: Fleet → Rates (`fleet_to_rates.py`)

**Input:** Effective fleet capacity reduction
**Output:** Freight rate increase (% above baseline per route)
**Method:** Elasticity-based model calibrated to 2024 event

---

## Design Principles

1. **Transparency over sophistication** — Each layer is interpretable and explainable
2. **Deterministic, not stochastic** — No random walk or Monte Carlo at this stage (can be added later)
3. **Modular interfaces** — Each layer's output is independent module, enabling testing and reuse
4. **2024 calibration anchor** — All models must reproduce or plausibly explain 2024 event dynamics
5. **No LLM or black-box ML** — All modeling choices are human-made and documented

---

## Implementation Notes

- Each layer function raises `NotImplementedError` with guidance on next steps
- Placeholders marked with `# TODO:` comments listing required data and decisions
- All layers assume quarterly resolution (Q3 2026 – Q2 2028)
- No layer should depend on future layers; all dependencies flow downward only
