# ADR-007: Layer 1 v1 → v2 — lagged regression replaced by a regime-based Monte Carlo engine

**Status:** Accepted (2026-06-04)

> Numbering note: ADR-001–006 are the foundational planning decisions recorded in
> ROADMAP.md's decision log (quarterly resolution, dual baseline, three scenarios,
> canal-impact-only, elasticity freight model). They were never split into separate
> files; this is the first standalone ADR. The Layer 1 v1→v2 change is recorded here
> as ADR-007.

## Context

Layer 1 v1 was a **lagged linear regression**: `lake_anomaly_m = a + b·ONI(t−2)`,
fit on the full ACP daily Gatún record (1965→present, 727 monthly points). It was
highly significant but **weak** (r² ≈ 0.19, slope −0.23 m/°C) and, critically, it
**understated the dry-season minima that actually trigger canal restrictions** — it
projected ~82 ft troughs where 1998 and 2016 observed ~78 ft.

The diagnostic review (`docs/findings/data_review_notes.md`) showed why: the
dry-season minimum is **not** a function of ENSO alone. It is driven by an
**interaction** between the **starting condition** (1-Dec prior-year lake level) and
**ENSO peak** (peak ONI), and the response is **threshold-like** — catastrophic
minima occur only when a strong ENSO and a depleted start coincide (1998, 2016,
2020, 2024), while a Super El Niño from a full pool is defended (1973). A single
regression line cannot represent a threshold interaction, and a point estimate hides
the two most important features for the audience: the **bimodal** failure structure
and the **compound (two-year)** risk.

## Decision

Replace v1 with a **regime-based Monte Carlo scenario engine** (built across four
tasks):

1. **Regime classifier** (`layers/regimes.py`): (Dec-1 start × peak ONI) → one of
   R1 Routine / R2 Stressed-but-buffered / R3 Compounded-crash / R4 Depleted-routine.
2. **Analog trajectory sampler + ACP management response** (`layers/trajectory.py`):
   sample a real historical analog's daily trajectory for the regime, shift to the
   requested start, and apply a piecewise ACP defense with a hard 78 ft floor.
3. **Monte Carlo scenario engine** (`scenarios/dry_season.py`): sample the
   starting-level and ENSO distributions, classify, sample + manage a trajectory,
   and aggregate into a **two-horizon (2026-27, 2027-28) distribution**.

Embedded sub-decisions:

- **R3 low-start cut revised 84.0 → 84.5 ft** — moves the buffer-zone Super crashes
  (1998/2016, start 84.11 ft) into R3, giving non-overlapping R2/R3 outcome ranges.
- **Monte Carlo / probabilistic Layer 1** — relaxes the original "no Monte Carlo,
  single trajectory per scenario" principle, for Layer 1 only.
- **78 ft treated as an ACP-defended floor** (a management-response layer), not a
  natural hydrological limit.
- **v1 (`layers/enso_to_lake.py`) deprecated** but kept for reference until the
  Phase 5 article ships.

## Rationale

- **Fidelity to the mechanism.** The regime structure captures the start×ENSO
  threshold interaction that the linear model structurally cannot.
- **The tails are the point.** A point estimate erased the bimodal crash modes and
  the compound risk — exactly the publication-worthy findings. A distribution is
  required, so Monte Carlo is justified here.
- **Transparency preserved.** No black-box ML: the engine is transparent regime
  rules + historical **analog** sampling + a **documented** management response.
  Every step is explainable to a shipping economist (still satisfies Principle 2).
- **Honesty about small samples.** Analog sampling makes the (genuinely small) R2/R3
  evidence base explicit rather than smoothing it into a false-precision curve.

## Implications

- **Output contract changed:** Layer 1 now emits a **dry-season-minimum distribution
  per horizon** (with threshold-crossing probabilities and a regime breakdown), not a
  single quarterly anomaly. Layer 2 must consume a distribution (or its summary
  statistics). A **provisional "implied transit-day reduction"** is a placeholder for
  the Layer 2/3 handoff.
- **Determinism principle relaxed for Layer 1 only** (see CLAUDE.md §3). Layers 2–5
  remain deterministic for now.
- **Resolution exception:** Layer 1 v2 runs at **daily** resolution within the dry
  season; the cascade's headline output stays quarterly.
- **Known limitations carried forward:** no watershed rainfall data (covered by a
  ~10% residual unexpected-crash probability); small R2 (n=6) / R3 (n=4) analog
  pools → lumpy, bimodal R3 output; R4 (n=0) uses a documented R1-shape fallback;
  RONI→ONI offset is an approximation; NOAA's forecast horizon (~9 months) makes the
  2027-28 ENSO branch an assumption, not a forecast.
- **Cleanup owed:** remove `enso_to_lake.py` and `layer1_coefficients.yaml` after the
  article is published.

## Related

- v1 methodology: `docs/methodology/layer1_enso_to_lake.md`
- v2 build trail: `docs/findings/data_review_notes.md`,
  `docs/findings/regime_classification.md`,
  `docs/findings/management_response_calibration.md`,
  `docs/findings/layer1_v2_scenarios.md`
- Inputs: `docs/sources/01`–`05`
- ROADMAP.md → Layer 1 section and Decision log
