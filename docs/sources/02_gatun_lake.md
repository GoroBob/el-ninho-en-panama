# Source 02 — Gatún Lake water levels

**Status: ✅ RESOLVED.** The Panama Canal Authority (ACP) publishes a downloadable
**daily** Gatún Lake level history (1965 → present) as a CSV, linked from its
"Gatun Water Level Indicators" page. This is now the authoritative source for
Layer 1 and **replaces** the small curated set used initially. *(The earlier
"known gap" curated dataset is retained only as an offline fallback in
`build_gatun.py`.)*

**Date accessed:** 2026-06-04

## What it measures

Daily water-surface elevation of **Gatún Lake**, the main Panama Canal reservoir,
in **feet on the Precise Level Datum (PLD)**. Operationally the lake runs roughly
within an **82–88 ft** band; sustained drops below ~81–82 ft trigger draft
restrictions and transit caps (that mapping is Layer 2's job).

## Source / URL

| Item | URL |
|------|-----|
| Indicators page (entry point) | https://evtms-rpts.pancanal.com/eng/h2o/index.html |
| **Gatún Lake Historical Water Levels (CSV)** ⭐ | https://evtms-rpts.pancanal.com/eng/h2o/Download_Gatun_Lake_Water_Level_History.csv |
| Gatún Water Level Projection (CSV) | https://evtms-rpts.pancanal.com/eng/h2o/Gatun_Water_Level_Projection.csv |
| Daily PDF indicator (level + draft + surcharge) | https://evtms-rpts.pancanal.com/eng/h2o/GatunWaterIndicators.pdf |
| Interactive dashboard (Tableau) | https://apps.pancanal.com/t/TI/views/GatunH2OIndicators/GatunWaterLevel |

## Time coverage

**1965-01-01 → present** (the 2026-06-04 download ran through 2026-06-02):
22,433 raw daily rows. After dropping sensor dropouts (encoded as `0.0`; 365
days, ~1.6%, e.g. a stretch in early 2002 and scattered holidays) → **22,068
valid daily rows / 727 monthly means**. Covers every major ENSO event since
1965 — including the canal-drought El Niños of 1982-83, 1997-98, 2015-16, 2018-19
and 2023-24.

## Units

Feet on the Precise Level Datum (PLD). We also carry meters (1 ft = 0.3048 m)
because the model contract is in meters.

## File format

Two columns: `DATE_LOG` (YYYY-MM-DD), `GATUN_LAKE_LEVEL(FEET)` (float). UTF-8, comma-delimited.

## Update frequency

Daily (the indicators page/PDF update each day; the CSV extends to ~2 days prior).

## License

ACP public operational report. No explicit redistribution license; treat as a
public-sector data product and attribute to the Panama Canal Authority.

## Gotchas

- **Sensor dropouts = `0.0`.** Filter anything `≤ 50 ft` as missing (all valid
  readings sit in the 77–89 ft range; there is nothing between).
- **Datum & units:** always feet/PLD. The operating band is narrow (~5 ft), so
  small errors matter; don't confuse level with depth.
- **Long-term/regime effects.** Over 60 years, water *demand* rose (notably the
  2016 Neopanamax expansion) and management practices changed, so the series is
  not stationary. We deseasonalise with a **1991–2020 monthly climatology** to
  isolate the ENSO signal, but a residual multi-decade trend is **not** removed —
  a known limitation for Layer 1 (see methodology).
- The separate **Projection CSV** is ACP's short-term forecast, not observations —
  do not mix it into the historical fit.

## Derived datasets (cross-check)

The 1991–2020 monthly climatology computed from this CSV matches the ACP PDF's
"Past 5 Years" panel closely (e.g. Jan 86.7 vs 86.5 ft, Dec 87.1 vs 87.2 ft),
confirming both are consistent.

## How we fetch it

```bash
poetry run python -m panama_model.data.fetch_gatun
```

Downloads the raw CSV to `data/raw/gatun_lake_history_acp.csv` and writes:
`data/processed/gatun_lake_daily.csv`, `data/processed/gatun_climatology.csv`
(1991–2020 base), and `data/processed/gatun_lake_monthly.csv` (monthly means +
anomalies, the file Layer 1 consumes). Idempotent; uses the system CA bundle
fallback for the ACP host (same as the ONI fetcher).
Implementation: [`src/panama_model/data/fetch_gatun.py`](../../src/panama_model/data/fetch_gatun.py).

---

## ACP Gatún Lake *projection* (short-term forecast) — added 2026-06-04

Separate from the historical record above, the ACP also publishes a **short-term
projection** of the Gatún level (its operational forecast, not observations).

- **Entry page:** https://evtms-rpts.pancanal.com/eng/h2o/index.html
- **Projection CSV (machine-readable):** https://evtms-rpts.pancanal.com/eng/h2o/Gatun_Water_Level_Projection.csv
- **Indicators PDF (chart):** https://evtms-rpts.pancanal.com/eng/h2o/GatunWaterIndicators.pdf
- **Access date:** 2026-06-04 · **Last projection upload (per PDF):** 2026-06-02 14:23 GMT-5

**What it contains:** a daily "Probable" projected lake level (ft, PLD) for the
coming weeks. On the 2026-06-04 snapshot it runs **2026-06-01 → 2026-08-05** and
stays within **84.8–85.2 ft**, declining gently from 85.2 ft (Jun 1, = the
official current level) to 84.8 ft (Aug 5).

**Forecast horizon:** ~2 months only.

**⚠️ Known limitations (important for the Layer 1 rebuild):**
- The projection **stops in early August 2026** — it does **not** reach the
  Nov 1 dry-season start, and does **not** cover the 2026-27 dry-season minimum
  (Dec–Apr), which is the canal-critical quantity. Use it only as the
  *starting-condition* signal heading into the dry season, not as the outcome.
- It is ACP's own operational estimate ("for reference purposes only").

**Snapshot stored:**
- `data/raw/acp_gatun_projection_2026-06-04.pdf` — raw indicators PDF.
- `data/processed/gatun_projection.csv` — `date, level_ft_projected, download_date, source`.
- `data/processed/gatun_projection_meta.json` — derived
  `projected_dry_season_start_level_ft` = **84.8 ft @ 2026-08-05** (the latest
  projected date, since the projection does not reach Nov 1).

**Data-quality caveat on this snapshot:** the precise daily projection CSV could
**not** be downloaded on 2026-06-04 (ACP host unreachable — DNS/connection
failure). Values in `gatun_projection.csv` were therefore **read from the
rendered indicators-PDF chart** at its x-axis tick marks, quantized to the
chart's 0.1-ft grid (start/end high-confidence; intermediate ticks ±0.1 ft).
**Re-fetch `Gatun_Water_Level_Projection.csv` for exact daily values when the
ACP host is reachable** (logged in task-1 data gaps).
