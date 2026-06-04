# Source 01 — NOAA Oceanic Niño Index (ONI)

**Source:** NOAA Climate Prediction Center (CPC), ERSST.v5
**URL (human):** https://origin.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php
**URL (machine-readable):** https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt
**Date accessed:** 2026-06-04

## What it measures

The ONI is NOAA CPC's primary operational index for identifying and ranking
El Niño / La Niña (ENSO) events. It is the **3-month running mean of sea-surface
temperature (SST) anomalies** in the Niño 3.4 region (5°N–5°S, 120°–170°W),
computed from the ERSST.v5 dataset against a centered 30-year base period
(updated every 5 years).

- **Positive ONI → El Niño** (warm phase): in Panama, associated with *reduced*
  rainfall over the Canal watershed and lower lake levels.
- **Negative ONI → La Niña** (cool phase): generally wetter over the watershed.

This negative ONI→lake relationship (with a lag) is exactly the hypothesis
Layer 1 models — see [`docs/methodology/layer1_enso_to_lake.md`](../methodology/layer1_enso_to_lake.md).

## Time coverage

DJF 1950 → present (the access on 2026-06-04 ran through **MAM 2026**), 916
seasonal rows. NOAA appends a new season monthly and may revise the most recent
months as ERSST.v5 is updated.

## Units & convention

- **Units:** °C SST anomaly.
- **Seasonal labels:** each row is a 3-month season (`DJF`, `JFM`, …, `NDJ`).
  Each season is attributed to its **center month** in our parsed CSV
  (`DJF → January`, `JFM → February`, …, `NDJ → December`). This makes the index
  joinable to monthly lake-level data.

## El Niño / La Niña classification thresholds

NOAA classifies an event when ONI meets/exceeds the threshold for **5
consecutive overlapping seasons**:

| Category (El Niño) | ONI threshold |
|--------------------|---------------|
| Weak               | ≥ +0.5 °C     |
| Moderate           | ≥ +1.0 °C     |
| Strong             | ≥ +1.5 °C     |
| Very strong        | ≥ +2.0 °C     |

(La Niña mirrors these with negative thresholds: ≤ −0.5, ≤ −1.0, …)

For reference, the recent **2023–24 El Niño** peaked at **ONI = +2.06 (NDJ 2023)**
— a "very strong"/super event — and decayed to neutral by mid-2024.

## Update frequency

Monthly (a new season is appended each month; recent values may be revised).

## License / usage

U.S. Government work produced by NOAA — public domain. Courtesy attribution to
NOAA/NWS Climate Prediction Center is appropriate.

## Gotchas

- The file is **whitespace-delimited** with a header row `SEAS YR TOTAL ANOM`.
  The ONI value is the `ANOM` column; `TOTAL` is the absolute SST (not used).
- The most recent 1–2 seasons are **preliminary** and may change on the next update.
- The base period is re-centered every 5 years, so historical ONI values can
  shift slightly between vintages. Treat the file as a single coherent vintage;
  re-fetch all of it rather than appending.
- Fetching with Python `requests` may fail with `CERTIFICATE_VERIFY_FAILED` in
  environments whose `certifi` bundle lacks the server's intermediate CA. Our
  fetch script falls back to the system CA bundle (`/etc/ssl/certs/ca-certificates.crt`).

## How we fetch it

```bash
poetry run python -m panama_model.data.fetch_oni
```

Writes the raw file to `data/raw/noaa_oni.txt` and a parsed
`data/processed/oni.csv` (`year, month, season_label, oni_value`). Idempotent.
Implementation: [`src/panama_model/data/fetch_oni.py`](../../src/panama_model/data/fetch_oni.py).
