# Source 04 — NOAA CPC probabilistic ENSO forecast

**Status: ✅ acquired (versioned snapshot).** NOAA Climate Prediction Center's
official probabilistic ENSO forecast, captured for the 2026–27 dry-season peak.

**Access date:** 2026-06-04 · **Forecast issue date:** 2026-05-14 ("Issued May 2026")

## Source / URLs

| Item | URL |
|------|-----|
| ENSO Diagnostic Discussion (narrative) | https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml |
| Official ENSO **Strength** Probabilities (+ data table) | https://cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/strengths/ |
| Probabilistic strength forecast (figures) | https://cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/probabilities.php |
| IRI ENSO Quick Look (cross-check) | https://iri.columbia.edu/our-expertise/climate/enso/ |

## What it contains

- A **narrative diagnostic discussion** (current conditions, model guidance, alert status).
- A **probabilistic strength forecast**: for each of 9 upcoming overlapping
  3-month seasons, the probability of each ENSO strength category, verified
  against the **Relative ONI (RONI)**, ERSSTv5, 1991–2020 base, Niño-3.4 region.

## Alert status & headline (this snapshot)

- **ENSO Alert System Status: El Niño Watch.**
- El Niño **96% likely in DJF (Dec 2026 – Feb 2027)**; 82% in May–Jul 2026.
- "Substantial uncertainty in the peak strength … **no strength categorization
  exceeding a 37% chance**" (the 37% is NDJ Very Strong; the DJF peak max is 31%).

## Strength categories & ONI/RONI thresholds

| Category | RONI/ONI threshold | DJF 2026-27 probability |
|----------|--------------------|-------------------------|
| Neutral | −0.5 < index < 0.5 | 4% |
| Weak El Niño | 0.5 ≤ index < 1.0 | 11% |
| Moderate El Niño | 1.0 ≤ index < 1.5 | 25% |
| Strong El Niño | 1.5 ≤ index < 2.0 | 29% |
| Very Strong / Super El Niño | index ≥ 2.0 | 31% |

(La Niña categories all 0% for DJF.) **Sum = 100%; El Niño total = 96%.**

## Issue cadence

**Monthly, on the 2nd Thursday**, alongside the ENSO Diagnostics Discussion.
This snapshot = 14 May 2026; the next discussion was scheduled for 11 June 2026.

## ⚠️ Limitation — forecast horizon

NOAA's reliable ENSO horizon ends **~9 months out**. From a May/June 2026 issue
that covers the **2026-27** winter peak (DJF) well, but it **does not cover the
2027-28 dry season** — for later years we must fall back on climatological /
scenario reasoning, not this forecast. The peak-strength split is also genuinely
uncertain at this lead (no category > 37%), so downstream logic should treat the
full probability distribution, not a single "expected" category.

## Files stored (snapshot, in `data/raw/`)

| File | Contents |
|------|----------|
| `noaa_enso_forecast_2026-06-04.pdf` | rendered archive (discussion text + strength figure) |
| `noaa_enso_forecast_2026-06-04.txt` | verbatim diagnostic-discussion narrative |
| `noaa_enso_forecast_2026-06-04.json` | parsed DJF probability table (category, probability, peak_oni_range_low/high) + metadata |
| `noaa_enso_discussion_2026-06-04.html` | raw discussion HTML (true raw source) |
| `noaa_enso_strengths_2026-06-04.html` | raw strengths page HTML (contains the numeric table) |
| `noaa_enso_fig07_2026-06-04.gif`, `…fig08…gif` | official probability figures |

## Gotchas

- The discussion is published as **HTML, not PDF**; the `.pdf` we store is a
  rendered archive of the official text + Fig. 8 (the raw HTML is also saved).
- The strength **probabilities live in a data table** on the RONI "strengths"
  page (parsed here), and as figures (Figs 7–8); `probabilities.php` itself is a
  JS stub that returns no data when fetched directly.
- Probabilities are **RONI-based** (relative to a warming-adjusted baseline), not
  the traditional absolute ONI — relevant if comparing category boundaries to the
  historical ONI series used elsewhere in this project.
