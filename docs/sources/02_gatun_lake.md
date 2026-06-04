# Source 02 — Gatún Lake water levels

**Status: PARTIAL — known data gap.** A clean, machine-readable, multi-decade
Gatún Lake level series is **not** available for automated download. We have
assembled a small **curated** calibration dataset from reliable published
values, centered on the 2023–2025 El Niño drought and recovery (the project's
2024 calibration anchor). The full historical daily record (ACP, 1965–present)
requires **manual acquisition** — steps below.

**Date accessed:** 2026-06-04

## What it measures

Daily/average water-surface elevation of **Gatún Lake**, the main Panama Canal
reservoir, reported by the Panama Canal Authority (ACP) in **feet on the Precise
Level Datum (PLD)**. Operationally, the lake runs roughly within an **82–88 ft**
band; sustained drops below ~81–82 ft trigger draft restrictions and transit
caps (that mapping is Layer 2's job).

## Sources investigated

| Source | URL | Verdict |
|--------|-----|---------|
| ACP "Gatun Lake Water Levels" PDF indicator | https://evtms-rpts.pancanal.com/eng/h2o/GatunWaterIndicators.pdf | ✅ **Used.** Gives current official level + a **5-year monthly average climatology** (our seasonal baseline). Not a historical time series. |
| ACP AQUARIUS WebPortal | https://panama.aquaticinformatics.net/Data/Dashboard/1 | ⚠️ Has "To CSV / Excel / Text" export, but it is a JavaScript dashboard with no documented bulk API; the radar-sensor daily series only spans ~12 months. Requires manual interactive export. |
| ACP "Gatun Water Level Indicators" page | https://evtms-rpts.pancanal.com/eng/h2o/index.html | Front-end for the PDF/dashboard above. |
| Muñoz et al. 2025, *Drying of the Panama Canal in a Warming Climate*, GRL | https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2025GL117038 | 📄 Analyzes Gatún levels **1965–2014** + projections. Supporting Information S1/S2 may contain tabulated levels but is behind the publisher; not retrieved automatically. Good lead for the historical series. |
| US BTS data spotlight | https://www.bts.gov/data-spotlight/us-trade-and-impact-low-water-levels-gatun-lake-and-panama-canal | ✅ Cited spot values (Mar/Apr 2024). No bulk dataset exposed. |
| PIIE chart | https://www.piie.com/research/piie-charts/2024/gatun-lakes-lower-water-levels-imperil-panama-canal-2024 | ✅ Cited spot values (2023 lows, Aug-2024 recovery). Chart data not downloadable. |
| Woodwell Climate "7 graphics" | https://www.woodwellclimate.org/drought-panama-canal-7-graphics/ | Narrative + one datapoint; no downloadable data. |
| Newsroom Panama | https://newsroompanama.com/2025/04/05/panama-canal-gatun-lake-reaches-historic-highs-rainfall-and-good-water-management/ | ✅ Cited spot value (Feb 2025 = 88.9 ft). |

## Curated dataset (what we built)

Two committed-in-code artifacts (the source `data/` dir is git-ignored, so the
**provenance and values live in the build script**, and the CSVs are
regenerated from it):

1. **5-year monthly climatology** (ACP PDF "Past 5 Years" panel), the seasonal
   baseline used for anomalies (ft, PLD):

   | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
   |-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|-----|
   | 86.5| 85.3| 84.6| 83.8| 83.7| 84.1| 84.7| 85.0| 85.2| 85.5| 86.5| 87.2|

2. **Observed monthly spot values** (each tagged with source; `approx` = read
   from a chart/range statement):

   | Month | Level (ft) | kind | Source |
   |-------|-----------|------|--------|
   | 2023-08 | 79.6 | obs | Reuters via PIIE |
   | 2023-09 | 79.7 | obs | Reuters (24.2 m late Sep) |
   | 2023-11 | 81.0 | approx | PIIE/gcaptain (~80 ft Jun–Nov vs ~88 normal) |
   | 2024-03 | 80.0 | obs | US BTS |
   | 2024-04 | 79.0 | obs | US BTS (dry-season low) |
   | 2024-08 | 85.0 | obs | PIIE (recovery) |
   | 2025-02 | 88.9 | obs | Newsroom Panama |
   | 2026-06 | 85.2 | obs | ACP official PDF (Jun 4 2026) |

## Time coverage

Curated series: **Aug 2023 → Jun 2026** (8 monthly observations), spanning one
full ENSO cycle (rising El Niño → super peak → La Niña recovery). This is
sufficient to *calibrate and validate Layer 1 against the 2024 event*, but it is
**not** a continuous historical record and does **not** cover the 1997–98 or
2015–16 events with numeric levels (only their draft-restriction dates are
documented in the press).

## Units

Feet on the Precise Level Datum (PLD). We also carry meters (1 ft = 0.3048 m)
because the model contract is in meters.

## Update frequency

ACP updates the daily PDF/dashboard daily. Our curated set is static and
versioned in code.

## License

ACP indicators are public operational reports. News-derived figures are used as
factual data points with attribution. No redistribution license is implied for
the underlying ACP database.

## Gotchas

- **Datum & units:** always feet/PLD from ACP. Don't confuse with meters or with
  "depth." The operating band is narrow (~5 ft), so small errors matter.
- The **5-year climatology includes the 2023–24 drought years**, so it is
  slightly *depressed* relative to a true long-term normal (~87–88 ft full pool).
  Anomalies are therefore conservative (less negative than vs a pre-2015 normal).
- `approx` rows are lower-confidence; the regression is sensitive to them given
  the small sample.

## How we fetch / build it

Automated download is **not** available for the historical series. We regenerate
the curated CSVs from the build script (values embedded with citations):

```bash
poetry run python -m panama_model.data.build_gatun
```

Outputs: `data/raw/gatun_lake_observations.csv`,
`data/processed/gatun_climatology.csv`, `data/processed/gatun_lake_monthly.csv`.
Implementation: [`src/panama_model/data/build_gatun.py`](../../src/panama_model/data/build_gatun.py).

### Manual acquisition of the full historical record (TODO / future work)

To replace the curated set with a true daily series:

1. **ACP AQUARIUS portal** → open the "Embalse Gatún" daily-average station →
   set a custom date range → **Export → To CSV**. Repeat per range / station.
2. **Muñoz et al. 2025 GRL** → request Supporting Information S1/S2 (1965–2014
   reconstructed/observed levels) from the publisher or corresponding author.
3. **ACP directly** → Hydrometeorology Division (División de Agua) publishes
   historical lake levels on request; FOIA-equivalent if needed.

Once a continuous series exists, drop it into `data/processed/gatun_lake_monthly.csv`
with the same schema and refit (`python -m panama_model.layers.enso_to_lake`).
