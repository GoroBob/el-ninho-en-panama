# `data/raw/`

Unmodified source data, exactly as downloaded from external providers. **Nothing
here is committed** (see `.gitignore`) except this README and `.gitkeep` — raw
files are reproducible by re-running the fetch scripts.

## Expected contents

| File | Source | Produced by |
|------|--------|-------------|
| `noaa_oni.txt` | NOAA CPC Oceanic Niño Index (ascii) | `python -m panama_model.data.fetch_oni` |
| `gatun_lake_history_acp.csv` | Panama Canal Authority — official daily Gatún level history (1965→present) | `python -m panama_model.data.fetch_gatun` |

## Conventions

- Files are stored verbatim. Do not hand-edit. Parsing/cleaning happens in the
  fetch/processing scripts, which write to `data/processed/`.
- If a source requires manual download, document the exact steps in the relevant
  `docs/sources/*.md` file so the file can be reproduced.
