"""
Fetch and process the official ACP Gatún Lake daily water-level history.

The Panama Canal Authority (ACP) publishes a downloadable CSV of **daily** Gatún
Lake levels (feet, Precise Level Datum) from 1965 to present, linked from its
"Gatun Water Level Indicators" page. This is the authoritative historical series
and *supersedes* the small curated set previously built by ``build_gatun.py``
(which is kept only as an offline fallback).

Source (page):
    https://evtms-rpts.pancanal.com/eng/h2o/index.html
Source (CSV):
    https://evtms-rpts.pancanal.com/eng/h2o/Download_Gatun_Lake_Water_Level_History.csv

Usage:
    poetry run python -m panama_model.data.fetch_gatun

Idempotent: overwrites the raw download and all processed outputs on each run.

Outputs:
    data/raw/gatun_lake_history_acp.csv    raw download, unchanged
    data/processed/gatun_lake_daily.csv    date, gatun_level_ft, gatun_level_m
    data/processed/gatun_climatology.csv   month, clim_level_ft, clim_level_m
    data/processed/gatun_lake_monthly.csv  year, month, gatun_level_ft, gatun_level_m,
                                           clim_level_ft, anomaly_ft, anomaly_m, kind

The monthly + climatology outputs share the exact schema that Layer 1
(``enso_to_lake.py``) consumes, so the model refits on real data with no code
change.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import requests

FT_TO_M = 0.3048

CSV_URL = "https://evtms-rpts.pancanal.com/eng/h2o/Download_Gatun_Lake_Water_Level_History.csv"

REPO_ROOT = Path(__file__).resolve().parents[3]
RAW_PATH = REPO_ROOT / "data" / "raw" / "gatun_lake_history_acp.csv"
DAILY_PATH = REPO_ROOT / "data" / "processed" / "gatun_lake_daily.csv"
CLIM_PATH = REPO_ROOT / "data" / "processed" / "gatun_climatology.csv"
MONTHLY_PATH = REPO_ROOT / "data" / "processed" / "gatun_lake_monthly.csv"

REQUEST_TIMEOUT_SECONDS = 120
SYSTEM_CA_BUNDLE = Path("/etc/ssl/certs/ca-certificates.crt")

# Gatún operates ~78–89 ft; the raw feed encodes missing days as 0.0. Anything
# at or below this floor is treated as a sensor dropout, not a real reading.
MIN_PLAUSIBLE_FT = 50.0

# WMO standard 30-year normal used as the seasonal climatology base period.
CLIM_BASE_START = 1991
CLIM_BASE_END = 2020


def download_csv(url: str = CSV_URL, raw_path: Path = RAW_PATH) -> str:
    """Download the raw ACP history CSV and save it verbatim.

    Falls back to the system CA bundle when ``certifi`` lacks the ACP server's
    intermediate certificate (same workaround as the ONI fetcher).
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


def load_daily(raw_path: Path = RAW_PATH) -> pd.DataFrame:
    """Parse and clean the raw daily series.

    Returns:
        DataFrame with columns ``date`` (datetime), ``gatun_level_ft``,
        ``gatun_level_m``; sensor dropouts (level <= ``MIN_PLAUSIBLE_FT``) dropped.
    """
    df = pd.read_csv(raw_path)
    df.columns = ["date", "gatun_level_ft"]
    df["date"] = pd.to_datetime(df["date"])
    df = df[df["gatun_level_ft"] > MIN_PLAUSIBLE_FT].copy()
    df["gatun_level_m"] = (df["gatun_level_ft"] * FT_TO_M).round(4)
    return df.sort_values("date").reset_index(drop=True)


def build_climatology(daily: pd.DataFrame) -> pd.DataFrame:
    """Compute the monthly seasonal climatology over the WMO normal period.

    Returns:
        DataFrame with columns ``month``, ``clim_level_ft``, ``clim_level_m``.
    """
    base = daily[
        (daily["date"].dt.year >= CLIM_BASE_START) & (daily["date"].dt.year <= CLIM_BASE_END)
    ]
    clim = base.groupby(base["date"].dt.month)["gatun_level_ft"].mean()
    clim = clim.reindex(range(1, 13))
    out = pd.DataFrame(
        {
            "month": range(1, 13),
            "clim_level_ft": clim.round(2).to_numpy(),
            "clim_level_m": (clim * FT_TO_M).round(4).to_numpy(),
        }
    )
    return out


def build_monthly(daily: pd.DataFrame, clim: pd.DataFrame) -> pd.DataFrame:
    """Aggregate daily levels to monthly means and attach anomalies.

    Returns:
        DataFrame matching the schema Layer 1 consumes (year, month, level,
        climatology, anomaly, kind).
    """
    monthly = (
        daily.assign(year=daily["date"].dt.year, month=daily["date"].dt.month)
        .groupby(["year", "month"], as_index=False)["gatun_level_ft"]
        .mean()
    )
    clim_map = clim.set_index("month")["clim_level_ft"]
    monthly["gatun_level_ft"] = monthly["gatun_level_ft"].round(3)
    monthly["gatun_level_m"] = (monthly["gatun_level_ft"] * FT_TO_M).round(4)
    monthly["clim_level_ft"] = monthly["month"].map(clim_map).round(2)
    monthly["anomaly_ft"] = (monthly["gatun_level_ft"] - monthly["clim_level_ft"]).round(4)
    monthly["anomaly_m"] = (monthly["anomaly_ft"] * FT_TO_M).round(4)
    monthly["kind"] = "obs"
    return monthly[
        [
            "year",
            "month",
            "gatun_level_ft",
            "gatun_level_m",
            "clim_level_ft",
            "anomaly_ft",
            "anomaly_m",
            "kind",
        ]
    ]


def main() -> None:
    """Download, clean, and persist the official ACP Gatún series (idempotent)."""
    download_csv()
    daily = load_daily()
    clim = build_climatology(daily)
    monthly = build_monthly(daily, clim)

    DAILY_PATH.parent.mkdir(parents=True, exist_ok=True)
    daily[["date", "gatun_level_ft", "gatun_level_m"]].to_csv(DAILY_PATH, index=False)
    clim.to_csv(CLIM_PATH, index=False)
    monthly.to_csv(MONTHLY_PATH, index=False)

    span = f"{daily['date'].min():%Y-%m-%d} -> {daily['date'].max():%Y-%m-%d}"
    print(f"ACP Gatún history: {len(daily)} valid daily rows ({span})")
    print(f"  raw:        {RAW_PATH}")
    print(f"  daily:      {DAILY_PATH}")
    print(f"  climatology:{CLIM_PATH}  (base {CLIM_BASE_START}-{CLIM_BASE_END})")
    print(f"  monthly:    {MONTHLY_PATH}  ({len(monthly)} months)")


if __name__ == "__main__":
    main()
