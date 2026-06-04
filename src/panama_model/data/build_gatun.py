"""
Build a curated Gatún Lake water-level dataset for Layer 1 calibration.

.. note::
   **SUPERSEDED (kept as an offline fallback only).** The official ACP daily
   history (1965–present) is now downloadable and is fetched by
   ``panama_model.data.fetch_gatun``, which writes the same processed files from
   real data. Prefer that. This module remains for offline use / provenance of
   the originally-curated calibration points. Running it will *overwrite* the
   processed files with the small curated set — re-run ``fetch_gatun`` afterward.

There was **no clean, machine-readable, multi-decade Gatún Lake level series**
available for automated download at the time this was written (see
``docs/sources/02_gatun_lake.md``). The Panama Canal Authority (ACP) published
daily levels via a JavaScript dashboard (AQUARIUS WebPortal) and a daily PDF
indicator; the bulk CSV link was found later.

To unblock Layer 1 we therefore curate two committed-in-code artifacts from
reliable, citable published values:

1. A **5-year monthly climatology** read directly from the ACP "Gatun Lake
   Water Levels" PDF indicator (the "Past 5 Years" average bar chart). This is
   the seasonal baseline used to compute level anomalies.
2. A set of **observed monthly spot values** spanning the 2023–2025 El Niño
   drought and recovery (the project's calibration anchor), each tagged with its
   source. Values flagged ``approx`` are read off published charts / range
   statements rather than exact figures.

Because the source ``data/`` directory is git-ignored, the *provenance lives in
this script* (and in the source doc), and the CSVs are regenerated from it:

    poetry run python -m panama_model.data.build_gatun

Outputs (overwritten on each run):
    data/raw/gatun_lake_observations.csv   year, month, gatun_level_ft, kind, source
    data/processed/gatun_climatology.csv   month, clim_level_ft, clim_level_m
    data/processed/gatun_lake_monthly.csv  year, month, gatun_level_ft, gatun_level_m,
                                           clim_level_ft, anomaly_ft, anomaly_m, kind

Units: ACP reports Gatún level in feet on the Precise Level Datum (PLD).
We also carry meters (1 ft = 0.3048 m) since the model contract is in meters.
"""

from __future__ import annotations

import csv
from pathlib import Path

FT_TO_M = 0.3048

REPO_ROOT = Path(__file__).resolve().parents[3]
RAW_PATH = REPO_ROOT / "data" / "raw" / "gatun_lake_observations.csv"
CLIM_PATH = REPO_ROOT / "data" / "processed" / "gatun_climatology.csv"
MONTHLY_PATH = REPO_ROOT / "data" / "processed" / "gatun_lake_monthly.csv"

# 5-year monthly average Gatún level (ft, PLD), read from the ACP "Gatun Lake
# Water Levels" PDF indicator, "Gatun Lake Average Water Levels for the Past 5
# Years" panel (accessed 2026-06-04).
# Source: https://evtms-rpts.pancanal.com/eng/h2o/GatunWaterIndicators.pdf
CLIMATOLOGY_FT: dict[int, float] = {
    1: 86.5,
    2: 85.3,
    3: 84.6,
    4: 83.8,
    5: 83.7,
    6: 84.1,
    7: 84.7,
    8: 85.0,
    9: 85.2,
    10: 85.5,
    11: 86.5,
    12: 87.2,
}

# Observed monthly Gatún levels (ft, PLD). `kind` is "obs" for a specific cited
# figure or "approx" for a value read from a chart / range statement.
# Each row carries its source so the curated series is auditable.
OBSERVATIONS: list[dict[str, object]] = [
    {
        "year": 2023,
        "month": 8,
        "gatun_level_ft": 79.6,
        "kind": "obs",
        "source": "Reuters via PIIE (Aug 2023 low ~79.6 ft)",
    },
    {
        "year": 2023,
        "month": 9,
        "gatun_level_ft": 79.7,
        "kind": "obs",
        "source": "Reuters via PIIE (late Sep 2023 = 24.2 m ~ 79.7 ft; normal Sep ~26.6 m)",
    },
    {
        "year": 2023,
        "month": 11,
        "gatun_level_ft": 81.0,
        "kind": "approx",
        "source": "PIIE/gcaptain (hovered ~80 ft Jun–Nov 2023 vs normal ~88 ft)",
    },
    {
        "year": 2024,
        "month": 3,
        "gatun_level_ft": 80.0,
        "kind": "obs",
        "source": "US BTS data spotlight (Mar 2024 ~80 ft)",
    },
    {
        "year": 2024,
        "month": 4,
        "gatun_level_ft": 79.0,
        "kind": "obs",
        "source": "US BTS data spotlight (Apr 2024 dry-season low ~79 ft)",
    },
    {
        "year": 2024,
        "month": 8,
        "gatun_level_ft": 85.0,
        "kind": "obs",
        "source": "PIIE (Aug 2024 recovery to ~85 ft, near 5-yr avg 85.3)",
    },
    {
        "year": 2025,
        "month": 2,
        "gatun_level_ft": 88.9,
        "kind": "obs",
        "source": "Newsroom Panama (Feb 7 2025 = 88.9 ft, historic highs)",
    },
    {
        "year": 2026,
        "month": 6,
        "gatun_level_ft": 85.2,
        "kind": "obs",
        "source": "ACP official PDF indicator (Jun 4 2026 = 85.2 ft)",
    },
]


def write_observations(raw_path: Path = RAW_PATH) -> None:
    """Write the raw curated observations (with provenance) to CSV."""
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["year", "month", "gatun_level_ft", "kind", "source"]
    with raw_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(OBSERVATIONS)


def write_climatology(clim_path: Path = CLIM_PATH) -> None:
    """Write the 5-year monthly climatology (seasonal baseline) to CSV."""
    clim_path.parent.mkdir(parents=True, exist_ok=True)
    with clim_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["month", "clim_level_ft", "clim_level_m"])
        for month in range(1, 13):
            ft = CLIMATOLOGY_FT[month]
            writer.writerow([month, ft, round(ft * FT_TO_M, 4)])


def write_monthly(monthly_path: Path = MONTHLY_PATH) -> None:
    """Write observed levels joined to climatology, with anomalies, to CSV."""
    monthly_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "year",
        "month",
        "gatun_level_ft",
        "gatun_level_m",
        "clim_level_ft",
        "anomaly_ft",
        "anomaly_m",
        "kind",
    ]
    with monthly_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in OBSERVATIONS:
            month = int(row["month"])
            level_ft = float(row["gatun_level_ft"])
            clim_ft = CLIMATOLOGY_FT[month]
            anomaly_ft = level_ft - clim_ft
            writer.writerow(
                {
                    "year": row["year"],
                    "month": month,
                    "gatun_level_ft": level_ft,
                    "gatun_level_m": round(level_ft * FT_TO_M, 4),
                    "clim_level_ft": clim_ft,
                    "anomaly_ft": round(anomaly_ft, 4),
                    "anomaly_m": round(anomaly_ft * FT_TO_M, 4),
                    "kind": row["kind"],
                }
            )


def main() -> None:
    """Regenerate all curated Gatún Lake CSV artifacts (idempotent)."""
    write_observations()
    write_climatology()
    write_monthly()
    print(f"Wrote {len(OBSERVATIONS)} observed Gatún levels + 12-month climatology")
    print(f"  raw observations: {RAW_PATH}")
    print(f"  climatology:      {CLIM_PATH}")
    print(f"  monthly+anomaly:  {MONTHLY_PATH}")


if __name__ == "__main__":
    main()
