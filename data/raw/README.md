# `data/raw/`

Unmodified source data, exactly as downloaded from external providers. **Nothing
here is committed** (see `.gitignore`) except this README and `.gitkeep` —
script-fetched files are reproducible by re-running the fetch scripts; the dated
snapshots are point-in-time captures documented in `docs/sources/`.

## Contents

### Script-fetched (reproducible)

| File | Source | Produced by |
|------|--------|-------------|
| `noaa_oni.txt` | NOAA CPC Oceanic Niño Index (ascii) | `python -m panama_model.data.fetch_oni` |
| `gatun_lake_history_acp.csv` | Panama Canal Authority — official daily Gatún level history (1965→present) | `python -m panama_model.data.fetch_gatun` |
| `meiv2.data` | NOAA PSL Multivariate ENSO Index v2 (1979→present) | `python -m panama_model.data.build_layer1_diagnostics` (best-effort download) |

### Manually captured (dated snapshots — see `docs/sources/`)

| File | Source | Notes |
|------|--------|-------|
| `roni_v1_2026-06-04.txt` | NOAA CPC Relative ONI (RONI) ascii | ONI↔RONI reconciliation, Issue B (`docs/findings/regime_classification.md`) |
| `noaa_enso_forecast_2026-06-04.{pdf,txt,json}` | NOAA CPC ENSO probabilistic forecast | parsed DJF 2026-27 probabilities — `docs/sources/04_noaa_enso_forecast.md` |
| `noaa_enso_discussion_2026-06-04.html`, `noaa_enso_strengths_2026-06-04.html`, `noaa_enso_fig0{7,8}_2026-06-04.gif` | NOAA CPC (raw discussion + strength figures) | supporting raw artifacts for the forecast snapshot |
| `acp_gatun_projection_2026-06-04.pdf` | ACP "Gatun Lake Water Levels" indicators PDF | ACP short-term projection — `docs/sources/02_gatun_lake.md` |

### Deprecated / offline fallback

| File | Source | Status |
|------|--------|--------|
| `gatun_lake_observations.csv` | curated 8-point Gatún series (pre-ACP-CSV) | **offline fallback only** — superseded by `gatun_lake_history_acp.csv` (`build_gatun.py`) |

## Conventions

- Files are stored verbatim. Do not hand-edit. Parsing/cleaning happens in the
  fetch/processing scripts, which write to `data/processed/`.
- If a source requires manual download, the exact steps live in the relevant
  `docs/sources/*.md` file so the file can be reproduced.
- Dated snapshot filenames carry their access date (`YYYY-MM-DD`); re-capture (not
  re-run) to refresh.
