"""
Build Layer 1 *diagnostic* datasets for human review (NO modeling here).

Surfaces the ENSO <-> Gatún dry-season relationship as small CSVs so the model
structure can be chosen by inspection. This module fits nothing and runs no
regressions; the one "predicted" column reuses the **already-fitted** Layer 1
linear coefficients (``layer1_coefficients.yaml``) applied arithmetically.

Inputs (must exist; regenerate with the data scripts):
    data/processed/oni.csv               NOAA ONI (1950-present)
    data/processed/gatun_lake_daily.csv  ACP daily Gatún level (1965-present)
    data/processed/gatun_climatology.csv 1991-2020 monthly climatology
    data/raw/meiv2.data                  NOAA PSL MEI.v2 (1979-present), optional

Outputs -> data/processed/diagnostics/:
    enso_vs_dryseason_minimum.csv
    enso_bucket_summary.csv
    drought_recovery_profiles.csv
    layer1_linear_residuals.csv

Definitions
-----------
* "Dry season of year Y" spans **Dec(Y-1) -> Apr(Y)** (the user's convention,
  e.g. Dec 2015-Apr 2016 == dry season 2016).
* ``peak_oni`` / ``peak_mei`` = peak index over **May(Y-1) -> Apr(Y)**.
* ENSO category (El Niño peak-ONI bins, NOAA-standard):
  Neutral <0.5 | Weak 0.5-0.9 | Moderate 1.0-1.4 | Strong 1.5-1.9 | Super >=2.0.
  NOTE: La Niña / cool years fall in "Neutral" here (single-event peak basis).

Usage:
    poetry run python -m panama_model.data.build_layer1_diagnostics
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import requests

FT_TO_M = 0.3048

MEI_URL = "https://psl.noaa.gov/enso/mei/data/meiv2.data"
SYSTEM_CA_BUNDLE = Path("/etc/ssl/certs/ca-certificates.crt")

REPO_ROOT = Path(__file__).resolve().parents[3]
PROC = REPO_ROOT / "data" / "processed"
ONI_CSV = PROC / "oni.csv"
DAILY_CSV = PROC / "gatun_lake_daily.csv"
CLIM_CSV = PROC / "gatun_climatology.csv"
MEI_RAW = REPO_ROOT / "data" / "raw" / "meiv2.data"
OUT_DIR = PROC / "diagnostics"

YEARS = range(1965, 2026)  # dry-season years 1965..2025 (one row each)
DRY_MONTHS = (12, 1, 2, 3, 4)  # Dec(Y-1) + Jan..Apr(Y)
RECOVERY_THRESHOLD_FT = 82.0  # "drought" dry-season-minimum cutoff


# --------------------------------------------------------------------------- #
# Index loaders
# --------------------------------------------------------------------------- #
def load_oni_monthly() -> dict[tuple[int, int], float]:
    """(year, center-month) -> ONI value."""
    df = pd.read_csv(ONI_CSV)
    return {(int(r.year), int(r.month)): float(r.oni_value) for r in df.itertuples()}


def download_mei() -> bool:
    """Download MEI.v2 to data/raw/meiv2.data if absent. Returns True on success.

    Best-effort: on any network/SSL failure we simply proceed without MEI (the
    column is left blank rather than invented).
    """
    if MEI_RAW.exists():
        return True
    try:
        try:
            resp = requests.get(MEI_URL, timeout=60)
        except requests.exceptions.SSLError:
            resp = requests.get(MEI_URL, timeout=60, verify=str(SYSTEM_CA_BUNDLE))
        resp.raise_for_status()
        MEI_RAW.parent.mkdir(parents=True, exist_ok=True)
        MEI_RAW.write_text(resp.text, encoding="utf-8")
        return True
    except Exception as exc:  # noqa: BLE001 - non-fatal; MEI is optional
        print(f"  (MEI download failed: {exc}; proceeding without MEI)")
        return False


def load_mei_monthly() -> dict[tuple[int, int], float]:
    """(year, month) -> MEI.v2, mapping each bimonthly column to its later month.

    Returns an empty dict if the MEI file is absent. -999.00 is treated as
    missing. Columns DJ,JF,FM,MA,AM,MJ,JJ,JA,AS,SO,ON,ND -> months 1..12.
    """
    if not MEI_RAW.exists():
        return {}
    out: dict[tuple[int, int], float] = {}
    for line in MEI_RAW.read_text().splitlines():
        parts = line.split()
        if len(parts) != 13:
            continue
        try:
            year = int(parts[0])
            vals = [float(x) for x in parts[1:]]
        except ValueError:
            continue
        for month, v in enumerate(vals, start=1):
            if v > -990:
                out[(year, month)] = v
    return out


def _window_months(year: int) -> list[tuple[int, int]]:
    """Months May(year-1) .. Apr(year), inclusive."""
    months = [(year - 1, m) for m in range(5, 13)]
    months += [(year, m) for m in range(1, 5)]
    return months


def peak_in_window(index: dict[tuple[int, int], float], year: int) -> float | None:
    """Peak (max) index value over May(year-1)..Apr(year); None if no data."""
    vals = [index[k] for k in _window_months(year) if k in index]
    return max(vals) if vals else None


def trough_in_window(index: dict[tuple[int, int], float], year: int) -> float | None:
    """Trough (min) index value over May(year-1)..Apr(year); None if no data."""
    vals = [index[k] for k in _window_months(year) if k in index]
    return min(vals) if vals else None


# --------------------------------------------------------------------------- #
# ENSO classification (categorisation, not modeling)
# --------------------------------------------------------------------------- #
def el_nino_category(peak_oni: float | None) -> str:
    """NOAA-standard El Niño strength by peak ONI."""
    if peak_oni is None:
        return "Unknown"
    if peak_oni >= 2.0:
        return "Super"
    if peak_oni >= 1.5:
        return "Strong"
    if peak_oni >= 1.0:
        return "Moderate"
    if peak_oni >= 0.5:
        return "Weak"
    return "Neutral"


def enso_dominant(peak: float | None, trough: float | None) -> str:
    """Dominant ENSO state of a window, allowing La Niña labels (for next-year)."""
    if peak is None or trough is None:
        return "Unknown"
    if trough <= -0.5 and abs(trough) >= peak:
        if trough <= -1.5:
            return "La Nina-Strong"
        if trough <= -1.0:
            return "La Nina-Moderate"
        return "La Nina-Weak"
    if peak >= 0.5:
        return el_nino_category(peak)
    return "Neutral"


# --------------------------------------------------------------------------- #
# Builders
# --------------------------------------------------------------------------- #
def build_enso_vs_min(
    daily: pd.DataFrame,
    oni: dict,
    mei: dict,
) -> pd.DataFrame:
    """One row per dry-season year with peak indices and the dry-season minimum."""
    daily = daily.set_index("date").sort_index()
    rows = []
    for y in YEARS:
        start = pd.Timestamp(year=y - 1, month=12, day=1)
        end = pd.Timestamp(year=y, month=4, day=30)
        window = daily.loc[start:end, "gatun_level_ft"]
        if window.empty:
            min_level = np.nan
            min_date = ""
        else:
            min_level = float(window.min())
            min_date = window.idxmin().strftime("%Y-%m-%d")

        peak_oni = peak_in_window(oni, y)
        peak_mei = peak_in_window(mei, y) if mei else None

        prior_dec1 = pd.Timestamp(year=y - 1, month=12, day=1)
        prior_level = (
            float(daily.loc[prior_dec1, "gatun_level_ft"]) if prior_dec1 in daily.index else np.nan
        )

        rows.append(
            {
                "year": y,
                "peak_oni": round(peak_oni, 2) if peak_oni is not None else np.nan,
                "peak_mei": round(peak_mei, 2) if peak_mei is not None else np.nan,
                "enso_category": el_nino_category(peak_oni),
                "dryseason_min_level_ft": round(min_level, 2) if min_level == min_level else np.nan,
                "dryseason_min_date": min_date,
                # ACP rainfall gauge data is NOT in our holdings -> left blank.
                "prior_year_wet_season_rainfall_mm": np.nan,
                "prior_year_end_level_ft": (
                    round(prior_level, 2) if prior_level == prior_level else np.nan
                ),
            }
        )
    return pd.DataFrame(rows)


def build_bucket_summary(ev: pd.DataFrame) -> pd.DataFrame:
    """Per-ENSO-category distribution of dry-season minima."""
    rows = []
    order = ["Neutral", "Weak", "Moderate", "Strong", "Super"]
    for cat in order:
        g = ev[ev["enso_category"] == cat].dropna(subset=["dryseason_min_level_ft"])
        if g.empty:
            continue
        lv = g["dryseason_min_level_ft"]
        rows.append(
            {
                "enso_category": cat,
                "n_events": int(len(g)),
                "min_level_median_ft": round(float(lv.median()), 2),
                "min_level_mean_ft": round(float(lv.mean()), 2),
                "min_level_p10_ft": round(float(lv.quantile(0.10)), 2),
                "min_level_p25_ft": round(float(lv.quantile(0.25)), 2),
                "min_level_p75_ft": round(float(lv.quantile(0.75)), 2),
                "min_level_p90_ft": round(float(lv.quantile(0.90)), 2),
                "min_level_minimum_ft": round(float(lv.min()), 2),
                "years_in_bucket": ",".join(str(int(x)) for x in g["year"]),
            }
        )
    return pd.DataFrame(rows)


def build_recovery_profiles(daily: pd.DataFrame, clim: dict, oni: dict, mei: dict) -> pd.DataFrame:
    """One row per dry-season minimum < RECOVERY_THRESHOLD_FT."""
    d = daily.set_index("date").sort_index()
    series = d["gatun_level_ft"]
    rows = []
    for y in YEARS:
        start = pd.Timestamp(year=y - 1, month=12, day=1)
        end = pd.Timestamp(year=y, month=4, day=30)
        window = series.loc[start:end]
        if window.empty or window.min() >= RECOVERY_THRESHOLD_FT:
            continue
        min_level = float(window.min())
        min_date = window.idxmin()
        after = series.loc[min_date:]

        def days_to(level: float) -> float:
            hit = after[after >= level]
            return float((hit.index[0] - min_date).days) if not hit.empty else np.nan

        # Recover to that day's climatological mean.
        clim_hit = after[after >= after.index.to_series().dt.month.map(clim).values]
        days_clim = float((clim_hit.index[0] - min_date).days) if not clim_hit.empty else np.nan

        wet = series.loc[
            pd.Timestamp(year=y, month=5, day=1) : pd.Timestamp(year=y, month=12, day=31)
        ]
        peak_recovery = float(wet.max()) if not wet.empty else np.nan

        peak_oni = peak_in_window(oni, y)
        nxt_peak = peak_in_window(oni, y + 1)
        nxt_trough = trough_in_window(oni, y + 1)

        rows.append(
            {
                "year": y,
                "min_level_ft": round(min_level, 2),
                "min_date": min_date.strftime("%Y-%m-%d"),
                "days_to_recover_to_84ft": days_to(84.0),
                "days_to_recover_to_86ft": days_to(86.0),
                "days_to_recover_to_climatology": days_clim,
                "peak_recovery_level_ft": (
                    round(peak_recovery, 2) if peak_recovery == peak_recovery else np.nan
                ),
                "enso_category_of_event": el_nino_category(peak_oni),
                "enso_category_of_following_year": enso_dominant(nxt_peak, nxt_trough),
            }
        )
    return pd.DataFrame(rows)


def build_linear_residuals(ev: pd.DataFrame, clim: dict) -> pd.DataFrame:
    """Apply the ALREADY-FITTED linear coefficients to peak_oni; no new fit."""
    from panama_model.layers.enso_to_lake import load_coefficients

    c = load_coefficients()
    slope, intercept = c["slope_m_per_oni"], c["intercept_m"]
    rows = []
    for r in ev.itertuples():
        if not (r.peak_oni == r.peak_oni) or not (
            r.dryseason_min_level_ft == r.dryseason_min_level_ft
        ):
            continue
        min_month = int(pd.Timestamp(r.dryseason_min_date).month) if r.dryseason_min_date else 4
        pred_anom_m = intercept + slope * r.peak_oni
        pred_level_ft = clim[min_month] + pred_anom_m / FT_TO_M
        rows.append(
            {
                "year": int(r.year),
                "peak_oni": r.peak_oni,
                "actual_dryseason_min_ft": r.dryseason_min_level_ft,
                "predicted_dryseason_min_ft": round(pred_level_ft, 2),
                "residual_ft": round(r.dryseason_min_level_ft - pred_level_ft, 2),
                "enso_category": r.enso_category,
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    """Build and write all four diagnostic CSVs, and print review numbers."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    daily = pd.read_csv(DAILY_CSV, parse_dates=["date"])
    clim_df = pd.read_csv(CLIM_CSV)
    clim = {int(r.month): float(r.clim_level_ft) for r in clim_df.itertuples()}
    oni = load_oni_monthly()
    download_mei()
    mei = load_mei_monthly()

    ev = build_enso_vs_min(daily, oni, mei)
    bucket = build_bucket_summary(ev)
    recovery = build_recovery_profiles(daily, clim, oni, mei)
    resid = build_linear_residuals(ev, clim)

    ev.to_csv(OUT_DIR / "enso_vs_dryseason_minimum.csv", index=False)
    bucket.to_csv(OUT_DIR / "enso_bucket_summary.csv", index=False)
    recovery.to_csv(OUT_DIR / "drought_recovery_profiles.csv", index=False)
    resid.to_csv(OUT_DIR / "layer1_linear_residuals.csv", index=False)

    print(
        f"MEI available: {bool(mei)} (years {min(y for y, _ in mei)}-{max(y for y, _ in mei)})"
        if mei
        else "MEI: NOT available"
    )
    print(
        f"enso_vs_dryseason_minimum: {len(ev)} rows; peak_mei present: {int(ev.peak_mei.notna().sum())}"
    )
    print("\n== bucket sizes ==")
    print(
        bucket[
            ["enso_category", "n_events", "min_level_mean_ft", "min_level_minimum_ft"]
        ].to_string(index=False)
    )
    print(f"\nrecovery events (<{RECOVERY_THRESHOLD_FT} ft): {len(recovery)}")
    print(
        recovery[
            ["year", "min_level_ft", "enso_category_of_event", "enso_category_of_following_year"]
        ].to_string(index=False)
    )
    print("\n== residual by category (actual - predicted) ==")
    grp = resid.groupby("enso_category")["residual_ft"].agg(["count", "mean", "std"]).round(2)
    print(grp.to_string())
    print("\n== most NEGATIVE residuals (worse than ONI predicts) ==")
    print(resid.nsmallest(6, "residual_ft").to_string(index=False))
    print("\n== strong/super events with mild minima (largest residual among Strong/Super) ==")
    ss = resid[resid.enso_category.isin(["Strong", "Super"])]
    print(ss.nlargest(6, "residual_ft").to_string(index=False))


if __name__ == "__main__":
    main()
