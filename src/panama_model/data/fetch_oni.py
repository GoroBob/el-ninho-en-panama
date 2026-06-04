"""
Fetch and process the NOAA Oceanic Niño Index (ONI).

The ONI is the 3-month running mean of ERSST.v5 sea-surface-temperature
anomalies in the Niño 3.4 region (5°N–5°S, 120°–170°W). It is NOAA CPC's
primary operational index for identifying El Niño (warm) and La Niña (cool)
events. Each value is labelled by a three-month season (DJF, JFM, ...); we
attribute each season to its *center* month (e.g. DJF -> January).

Source (human page):
    https://origin.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php
Source (machine-readable):
    https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt

Usage:
    poetry run python -m panama_model.data.fetch_oni

The script is idempotent: it overwrites both the raw download and the parsed
CSV on every run.

Outputs:
    data/raw/noaa_oni.txt          raw download, unchanged
    data/processed/oni.csv         columns: year, month, season_label, oni_value
"""

from __future__ import annotations

import csv
from pathlib import Path

import requests

ONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"

# Repo root = three parents up from this file:
# src/panama_model/data/fetch_oni.py -> src/panama_model/data -> src/panama_model
# -> src -> <repo root>
REPO_ROOT = Path(__file__).resolve().parents[3]
RAW_PATH = REPO_ROOT / "data" / "raw" / "noaa_oni.txt"
PROCESSED_PATH = REPO_ROOT / "data" / "processed" / "oni.csv"

# Each 3-month season is centered on its middle month. NOAA labels seasons by
# the first letter of each constituent month, e.g. DJF = Dec-Jan-Feb, centered
# on January.
SEASON_TO_CENTER_MONTH = {
    "DJF": 1,
    "JFM": 2,
    "FMA": 3,
    "MAM": 4,
    "AMJ": 5,
    "MJJ": 6,
    "JJA": 7,
    "JAS": 8,
    "ASO": 9,
    "SON": 10,
    "OND": 11,
    "NDJ": 12,
}

REQUEST_TIMEOUT_SECONDS = 60

# Some environments ship a `certifi` bundle that lacks the intermediate CA used
# by cpc.ncep.noaa.gov, which makes the default verified request fail with
# CERTIFICATE_VERIFY_FAILED even though the connection is fine. The Debian/Ubuntu
# system bundle does include it, so we fall back to it when present.
SYSTEM_CA_BUNDLE = Path("/etc/ssl/certs/ca-certificates.crt")


def download_oni(url: str = ONI_URL, raw_path: Path = RAW_PATH) -> str:
    """Download the raw ONI ascii file and save it verbatim.

    Args:
        url: Source URL for the ONI ascii table.
        raw_path: Destination path for the raw download.

    Returns:
        The raw file contents as text.
    """
    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
    except requests.exceptions.SSLError:
        if not SYSTEM_CA_BUNDLE.exists():
            raise
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS, verify=str(SYSTEM_CA_BUNDLE))
    response.raise_for_status()
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_text(response.text, encoding="utf-8")
    return response.text


def parse_oni(raw_text: str) -> list[dict[str, object]]:
    """Parse the raw ONI ascii table into structured records.

    The file is whitespace-delimited with a header line:
        SEAS  YR  TOTAL  ANOM
    where ANOM is the ONI value (°C anomaly) and SEAS is the season label.

    Args:
        raw_text: Contents of the raw ONI ascii file.

    Returns:
        A list of dict rows with keys: year, month, season_label, oni_value.
        Rows are ordered chronologically (as in the source file).
    """
    rows: list[dict[str, object]] = []
    for line in raw_text.splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        season_label, year_str, _total, anom_str = parts
        # Skip the header row (and any stray non-data lines).
        if season_label not in SEASON_TO_CENTER_MONTH:
            continue
        rows.append(
            {
                "year": int(year_str),
                "month": SEASON_TO_CENTER_MONTH[season_label],
                "season_label": season_label,
                "oni_value": float(anom_str),
            }
        )
    return rows


def write_csv(rows: list[dict[str, object]], processed_path: Path = PROCESSED_PATH) -> None:
    """Write parsed ONI rows to a CSV file, overwriting any existing file.

    Args:
        rows: Parsed ONI records from :func:`parse_oni`.
        processed_path: Destination CSV path.
    """
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["year", "month", "season_label", "oni_value"]
    with processed_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    """Download, parse, and persist the NOAA ONI dataset (idempotent)."""
    raw_text = download_oni()
    rows = parse_oni(raw_text)
    write_csv(rows)
    if rows:
        first, last = rows[0], rows[-1]
        coverage = (
            f"{first['season_label']} {first['year']} " f"-> {last['season_label']} {last['year']}"
        )
    else:
        coverage = "no rows parsed"
    print(f"Wrote {len(rows)} ONI rows ({coverage})")
    print(f"  raw:       {RAW_PATH}")
    print(f"  processed: {PROCESSED_PATH}")


if __name__ == "__main__":
    main()
