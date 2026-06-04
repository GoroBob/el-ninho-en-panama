# Source 05 — Ortega-Samaniego et al. (2025), *Maritime Transport* 📚 COMPARATIVE LITERATURE

> **Not a data source for our model.** This is **adjacent literature** — same causal
> chain, different methodology, complementary downstream scope. Cite it in the
> **written report (Phase 5)** when situating our work in the broader research
> program around the canal.

## Citation

Ortega-Samaniego, G., Grifoll, M., Sanchez-Espigares, J., & Fuentes, G. (2025).
*Impact of El Niño on Panama Canal Hydrology and Interoceanic Port Operations Using
Statistical and AI.* **Maritime Transport.** DOI: [10.5821/mt.15932](https://doi.org/10.5821/mt.15932)

- **URL:** https://revistes.upc.edu/index.php/MT/article/view/15932
- **Affiliations:** Universitat Politècnica de Catalunya (UPC); NHH Norwegian School of Economics
- **Date accessed:** 2026-06-04

## What it covers

Models the chain **ENSO → Panama Canal hydrology → canal restrictions → transits →
port operations**, extending downstream into **Port Waiting Time** at the adjacent
ports (Balboa, Cristóbal, Manzanillo, Colón) — the port-network spillover from
canal congestion.

## Methodology

Hybrid **SARIMAX + machine learning on residuals** (Random Forest / GRU): a
statistical seasonal model captures the structured signal, and an ML model learns
the residual nonlinearities. Essentially a general-purpose anomaly/forecasting
approach over the canal–port time series.

## Why it matters to us

- **Same causal chain** as our cascade (ENSO → hydrology → restrictions → transits),
  so it is a natural comparator for Layers 1–3.
- **Complementary downstream focus:** it carries the chain into **port waiting time
  at the adjacent ports**, which we do **not** model. This is the most useful
  contrast — it quantifies a spillover that sits just outside our scope.

## How our work differs

- We make the **starting condition × ENSO interaction an explicit regime**
  (1-Dec prior-year lake level × peak ONI → R1–R4), rather than an implicit
  statistical pattern learned by a hybrid model.
- We treat the **~78 ft floor as ACP-defended** (a management response layer), not
  as a natural hydrological limit.
- We produce a **probability-weighted, two-horizon scenario forecast** for the
  2026-27 and 2027-28 dry seasons (Monte Carlo over NOAA's ENSO distribution +
  the starting-level distribution), rather than a general-purpose anomaly-detection
  / forecasting model.

## Use in our work (Phase 5)

Cite as **adjacent literature** when framing the broader research program. In
particular, **acknowledge port-network spillover (port waiting time at Balboa,
Cristóbal, Manzanillo, Colón) as an effect outside our scope** that would
**compound** the canal-capacity and freight-rate impacts we model — i.e., our
estimates are conservative with respect to total system impact because they stop at
the canal and do not propagate into adjacent-port congestion.

## Gotchas / caveats

- Different methodology (statistical + ML residual learning) means direct numeric
  comparison of outputs is not apples-to-apples; use it for **qualitative**
  corroboration of the causal chain and for the **scope contrast**, not as a
  benchmark for our regime-model numbers.
