"""
Layer 1 (rebuild) — ENSO/starting-condition **regime classifier**.

Task 2 of the Layer 1 rebuild. The diagnostic review
(``docs/findings/data_review_notes.md``) showed the Gatún dry-season minimum is
driven by an *interaction* between the starting condition (the prior 1-December
lake level) and ENSO state (peak ONI for the dry season), with a threshold-like
response — catastrophic minima need both a strong ENSO and a depleted start. A
single regression cannot capture this; a small set of **regimes** can.

This module is a **deterministic classifier only**. It does not sample
trajectories (task 3) or run scenarios (task 4), and it does not touch the
existing linear-regression module (``enso_to_lake.py``), which stays intact
until task 4.

Four regimes:
    R1  Routine             high start, no/mild ENSO   -> buffered, no crash expected
    R2  Stressed buffered   high start, strong/super   -> usually buffered, can crash
    R3  Compounded crash    low start, any El Niño     -> catastrophic
    R4  Depleted routine    low start, neutral/La Niña -> low but not ENSO-driven

See ``docs/findings/regime_classification.md`` for the full write-up, the
resolution of Issue A (Aug-5 vs Dec-1 starting-level proxy) and Issue B
(ONI vs RONI), and the historical labeling.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
DIAG_CSV = REPO_ROOT / "data" / "processed" / "diagnostics" / "enso_vs_dryseason_minimum.csv"
OUT_CSV = REPO_ROOT / "data" / "processed" / "historical_regimes.csv"

# --------------------------------------------------------------------------- #
# Regime thresholds (ft on PLD for level; °C ONI for ENSO).
# These are the task's proposed starting hypotheses, kept UNCHANGED: see the
# methodology doc for why a 0.5-ft shift (R3 cut 84.0 -> 84.5) was evaluated but
# NOT applied (only 2 same-valued events would change label, below the task's
# documented ">=3 events" bar for an autonomous threshold shift).
# --------------------------------------------------------------------------- #
HIGH_START_FT = 85.0  # at/above -> clearly "high start"
LOW_START_FT = 84.0  # below -> "low / depleted start"; [84,85) is the buffer zone
STRONG_ONI = 1.5  # at/above -> Strong or Super El Niño
ELNINO_ONI = 0.5  # at/above -> any El Niño

# Level below which a dry-season minimum counts as a "crash".
CRASH_LEVEL_FT = 82.0

# Residual probability that a high-start, mild-ENSO year (regime R1) still
# crashes below CRASH_LEVEL_FT for reasons outside the model's two inputs
# (rainfall variability, etc.). Calibrated empirically on the R1 sub-82 cases
# 1977, 2014, 2017, 2019, 2023 -> 5/49 R1 years. (Higher than the task's 5-8%
# guess because there are 5 such residual crashes, not just the 2 named.)
UNEXPECTED_CRASH_PROBABILITY = 0.102
UNEXPECTED_CRASH_CALIBRATION_YEARS = (1977, 2014, 2017, 2019, 2023)

# --- Issue A: Aug-5 -> Dec-1 starting-level proxy (Approach 2: project a
# distribution; task 4 samples it). Empirical drift over 1965-2025 (n=60). The
# full empirical deltas are in data/processed/aug_to_dec_drift.json for bootstrap.
AUG5_TO_DEC1_DRIFT_MEAN_FT = 2.33
AUG5_TO_DEC1_DRIFT_STD_FT = 1.31

# --- Issue B: ONI vs RONI. Historical corr = 0.96, mean |diff| = 0.18 °C
# (< 0.2), so option (b) is used: HISTORICAL regimes are labeled on absolute
# ONI; task 4 translates NOAA's RONI-based forecast to ONI. CAUTION: at the
# high (Super) end in recent years RONI runs ~0.2-0.6 °C BELOW ONI (e.g. 2024
# ONI +2.06 vs RONI +1.49), so task 4 must apply a documented offset near the
# 1.5 / 2.0 boundaries rather than treating the indices as identical.
ONI_RONI_CORRELATION = 0.96
ONI_RONI_MEAN_ABS_DIFF = 0.18


def classify_regime(prior_dec1_level_ft: float | None, peak_oni: float | None) -> str | None:
    """Classify a dry season into a regime from its two drivers.

    Args:
        prior_dec1_level_ft: Gatún level (ft, PLD) on 1 December of the prior
            calendar year — the starting condition for the dry season.
        peak_oni: Peak ONI (°C) over the dry season's driving window.

    Returns:
        "R1", "R2", "R3", "R4", or None if either input is missing (NaN/None).
    """
    if prior_dec1_level_ft is None or peak_oni is None:
        return None
    if prior_dec1_level_ft != prior_dec1_level_ft or peak_oni != peak_oni:  # NaN guard
        return None

    if prior_dec1_level_ft < LOW_START_FT:
        # Low / depleted start.
        return "R3" if peak_oni >= ELNINO_ONI else "R4"
    # High start (>= LOW_START_FT), including the [84, 85) buffer zone.
    return "R2" if peak_oni >= STRONG_ONI else "R1"


def is_unexpected_crash(regime_label: str | None, observed_min_ft: float | None) -> bool:
    """Flag a residual crash the model's two inputs do not explain.

    True only for the **routine** regime (R1: high start + no/mild ENSO) when the
    observed dry-season minimum nonetheless fell below ``CRASH_LEVEL_FT``. These
    are the rainfall-driven surprises (2014, 2019, …) that the regime structure
    cannot anticipate and that ``UNEXPECTED_CRASH_PROBABILITY`` accounts for.

    Args:
        regime_label: Output of :func:`classify_regime`.
        observed_min_ft: Observed dry-season minimum level (ft).

    Returns:
        True if this is an unexplained R1 crash, else False.
    """
    if regime_label != "R1" or observed_min_ft is None or observed_min_ft != observed_min_ft:
        return False
    return observed_min_ft < CRASH_LEVEL_FT


def label_history(diag_csv: Path = DIAG_CSV) -> pd.DataFrame:
    """Label every historical dry season in the diagnostics file.

    Uses the **actual** prior-Dec-1 level (``prior_year_end_level_ft``) and peak
    ONI; Issue A's proxy only affects future forecasting (task 4), not history.

    Returns:
        DataFrame with the historical_regimes schema.
    """
    ev = pd.read_csv(diag_csv)
    out = pd.DataFrame()
    out["dry_season_year"] = ev["year"]
    out["prior_dec1_level_ft"] = ev["prior_year_end_level_ft"]
    out["peak_oni"] = ev["peak_oni"]
    out["enso_category"] = ev["enso_category"]
    out["regime_label"] = [
        classify_regime(d, o) for d, o in zip(out["prior_dec1_level_ft"], out["peak_oni"])
    ]
    out["dryseason_min_level_ft"] = ev["dryseason_min_level_ft"]
    out["is_unexpected_crash"] = [
        is_unexpected_crash(r, m)
        for r, m in zip(out["regime_label"], out["dryseason_min_level_ft"])
    ]
    return out


def main() -> None:
    """Write data/processed/historical_regimes.csv and print a summary."""
    df = label_history()
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)

    counts = df["regime_label"].value_counts(dropna=False).to_dict()
    print(f"Wrote {OUT_CSV} ({len(df)} rows)")
    print("Regime counts:", {str(k): int(v) for k, v in counts.items()})
    for lab in ("R1", "R2", "R3", "R4"):
        n = int((df["regime_label"] == lab).sum())
        if n < 3:
            print(f"  [SAMPLE-SIZE WARNING] {lab}: n={n} (<3)")
    nulls = list(df.loc[df["regime_label"].isna(), "dry_season_year"])
    print("Null-label years (missing inputs):", nulls)
    flagged = list(df.loc[df["is_unexpected_crash"], "dry_season_year"])
    print("Unexpected-crash years:", flagged)


if __name__ == "__main__":
    main()
