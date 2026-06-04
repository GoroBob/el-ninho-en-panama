"""
Layer 1 (rebuild) — analog **trajectory sampler** + ACP **management response**.

Task 3 of the Layer 1 rebuild. Two engines that turn a regime label (from
``regimes.py``) into a plausible Dec–April daily Gatún trajectory:

1. :func:`sample_trajectory` — analog sampling. For a regime, the analogs are the
   historical dry seasons labeled with that regime in
   ``data/processed/historical_regimes.csv``. We take a real analog's daily
   trajectory, shift it vertically so its 1-Dec value matches the requested
   start, and add small daily Gaussian noise so the ensemble is variable rather
   than a literal replay.
2. :func:`apply_management_response` — a transparent, piecewise model of ACP's
   defense: as the lake drops through thresholds, the daily decline is slowed by
   progressively larger amounts, with an aggressive floor defense near 78 ft.

This module does **not** run the Monte Carlo / scenario engine (task 4), connect
to the NOAA or ACP forecasts (task 4), or apply the RONI→ONI offset (task 4). It
also does not touch the linear-regression module ``enso_to_lake.py``.

**Important calibration note (double-counting).** The historical analog
trajectories are the *observed, already-managed* lake — the historical lows
(e.g. 1998/2016 ≈ 78.5 ft) are post-ACP-defense. So the management layer's
above-floor rates are calibrated *light* (see
``docs/findings/management_response_calibration.md``); its main active component
is the floor defense (≤79 ft) + hard floor at 78 ft, which matters for
task-4 draws more severe than any historical analog.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
DAILY_CSV = REPO_ROOT / "data" / "processed" / "gatun_lake_daily.csv"
REGIMES_CSV = REPO_ROOT / "data" / "processed" / "historical_regimes.csv"

DRY_SEASON_LEN = 151  # days, 1 Dec -> ~30 Apr (day index 0..150)
PERTURB_SIGMA_FT = 0.3  # daily Gaussian perturbation (kept at the starting value; see calib doc)
SIMILARITY_BANDWIDTH_FT = 0.7  # Gaussian kernel bandwidth for start-level weighting
# Pools below this are flagged "small sample". Set to 10 so both R2 (n=6) and
# R3 (n=4) are flagged while R1 (n=49) is not, per the task.
SMALL_SAMPLE_THRESHOLD = 10

# The residual unexpected-crash analogs (rainfall-driven R1 surprises), used when
# force_unexpected_crash=True. 2014 and 2019 carry is_unexpected_crash in task 2.
UNEXPECTED_CRASH_ANALOGS = (2014, 2019)

# --- ACP management response (piecewise rate reductions, ft/day) --------------
# Calibrated by leave-one-out against the four R3 events (see calib doc). Values
# are LIGHT above the floor because the analogs already embed historical ACP
# defense; the aggressive component is the floor defense + hard floor.
MGMT_THRESHOLDS_FT = (83.0, 81.5, 80.0, 79.0)
MGMT_RATE_REDUCTIONS_FT = (0.01, 0.03, 0.06, 0.30)  # paired with the thresholds above
MGMT_FLOOR_FT = 78.0  # hard empirical floor — modeled lake is clamped here


class NoAnalogsError(Exception):
    """Raised when a regime has no historical analogs to sample (e.g. R4)."""


@lru_cache(maxsize=1)
def _load_daily() -> pd.Series:
    """Daily Gatún level (ft) indexed by date (cached)."""
    return pd.read_csv(DAILY_CSV, parse_dates=["date"]).set_index("date")["gatun_level_ft"]


@lru_cache(maxsize=256)
def _cached_analog(year: int) -> pd.Series:
    """Cached analog trajectory for a year (keyed by year; uses cached daily)."""
    return _analog_trajectory(year, _load_daily())


def _analog_trajectory(year: int, daily: pd.Series) -> pd.Series:
    """Daily dry-season trajectory for one year, indexed by day-of-season 0..150.

    Dry season = 1 Dec (year-1) -> ~30 Apr (year). Internal sensor-dropout gaps
    are linearly interpolated (filling gaps in a real continuous series, not
    fabricating shape).
    """
    idx = pd.date_range(pd.Timestamp(year - 1, 12, 1), periods=DRY_SEASON_LEN, freq="D")
    s = daily.reindex(idx).interpolate(limit_direction="both")
    return s.reset_index(drop=True)


@lru_cache(maxsize=1)
def _regime_pools() -> dict[str, list[int]]:
    """Map each regime label to its list of analog dry-season years (cached)."""
    reg = pd.read_csv(REGIMES_CSV)
    pools: dict[str, list[int]] = {}
    for r in reg.itertuples():
        if isinstance(r.regime_label, str):
            pools.setdefault(r.regime_label, []).append(int(r.dry_season_year))
    return pools


def _select_analogs(
    pool: list[int],
    starting_level_ft: float,
    analogs: dict[int, pd.Series],
    n: int,
    rng: np.random.Generator,
    weight_by_similarity: bool,
) -> list[int]:
    """Draw ``n`` analog years from ``pool`` (uniform, or start-level weighted)."""
    if weight_by_similarity:
        dist = np.array([abs(analogs[a].iloc[0] - starting_level_ft) for a in pool])
        w = np.exp(-((dist / SIMILARITY_BANDWIDTH_FT) ** 2))
        w = w / w.sum()
    else:
        w = np.ones(len(pool)) / len(pool)
    return [pool[i] for i in rng.choice(len(pool), size=n, p=w)]


def sample_trajectory(
    regime_label: str,
    starting_level_ft: float,
    n_samples: int = 1,
    random_state: int | None = None,
    weight_by_similarity: bool = False,
    force_unexpected_crash: bool = False,
    exclude_years: tuple[int, ...] = (),
) -> list[pd.Series]:
    """Sample plausible daily dry-season trajectories for a regime by analog.

    Args:
        regime_label: "R1", "R2", "R3", or "R4".
        starting_level_ft: Requested 1-Dec starting level; every returned
            trajectory is shifted so its day-0 value equals this exactly.
        n_samples: Number of trajectories to return.
        random_state: Seed for reproducibility.
        weight_by_similarity: If True, weight analog selection by closeness of the
            analog's own 1-Dec level to ``starting_level_ft`` (Gaussian kernel,
            bandwidth ``SIMILARITY_BANDWIDTH_FT``). Default False (uniform), per
            the task's nominal default; **True is recommended for the small,
            heterogeneous R2/R3 pools** and is what the calibration and task 4 use.
        force_unexpected_crash: If True, ignore ``regime_label`` and sample from
            the residual unexpected-crash analogs (2014, 2019). Task 4 triggers
            this with the calibrated unexpected-crash probability.
        exclude_years: Analog years to drop from the pool — used for leave-one-out
            validation (e.g. hold 1998 out when testing 1998).

    Returns:
        A list of ``n_samples`` pandas Series, each indexed by day-of-dry-season
        (0..150) in feet. Each Series carries ``.attrs`` metadata:
        ``regime``, ``analog_pool_size``, ``small_sample`` (bool), ``analog_year``,
        ``starting_level_ft``, and ``note``.

    Raises:
        NoAnalogsError: If the regime has no analogs (e.g. R4 — never observed
            1965–2025). The sampler will not invent R4 trajectories by
            interpolating R1/R3.
        ValueError: If ``regime_label`` is unknown or ``n_samples`` < 1.
    """
    if n_samples < 1:
        raise ValueError("n_samples must be >= 1")

    if force_unexpected_crash:
        pool = list(UNEXPECTED_CRASH_ANALOGS)
        effective_regime = "UNEXPECTED_CRASH"
    else:
        pools = _regime_pools()
        if regime_label not in {"R1", "R2", "R3", "R4"}:
            raise ValueError(f"Unknown regime '{regime_label}'")
        pool = pools.get(regime_label, [])
        effective_regime = regime_label

    if exclude_years:
        pool = [y for y in pool if y not in set(exclude_years)]

    if not pool:
        raise NoAnalogsError(
            f"Regime {regime_label} has no historical analogs (n=0); cannot sample. "
            "R4 (low start + neutral/La Niña) was not observed 1965-2025. Task 4 "
            "must avoid R4 or use a documented fallback — do not interpolate."
        )

    analogs = {y: _cached_analog(y) for y in pool}
    rng = np.random.default_rng(random_state)
    chosen = _select_analogs(pool, starting_level_ft, analogs, n_samples, rng, weight_by_similarity)

    pool_n = len(pool)
    small = pool_n < SMALL_SAMPLE_THRESHOLD
    note = (
        f"Analog pool n={pool_n}; SMALL — ensemble reflects the specific historical "
        f"events {sorted(pool)} and cannot be smoothed away."
        if small
        else f"Analog pool n={pool_n}."
    )

    out: list[pd.Series] = []
    for year in chosen:
        base = analogs[year]
        shift = starting_level_ft - base.iloc[0]
        noise = rng.normal(0.0, PERTURB_SIGMA_FT, DRY_SEASON_LEN)
        noise[0] = 0.0  # anchor day-0 exactly at the requested start
        s = pd.Series(base.to_numpy() + shift + noise, index=range(DRY_SEASON_LEN))
        s.attrs = {
            "regime": effective_regime,
            "analog_pool_size": pool_n,
            "small_sample": small,
            "analog_year": year,
            "starting_level_ft": starting_level_ft,
            "note": note,
        }
        out.append(s)
    return out


def apply_management_response(raw_trajectory: pd.Series) -> pd.Series:
    """Apply ACP's piecewise defense to a raw daily trajectory.

    At each day, if the (defended) lake is below a threshold, the day's decline is
    slowed by that threshold's rate reduction; the effect compounds day to day
    until the lake recovers above the threshold. A hard floor (``MGMT_FLOOR_FT``,
    78 ft) caps how low the modeled lake can go.

    Args:
        raw_trajectory: Daily lake levels (ft), indexed by day-of-season.

    Returns:
        The modified daily trajectory (same index), with the same day-0 value.
    """
    raw = raw_trajectory.to_numpy(dtype=float)
    out = np.empty_like(raw)
    out[0] = raw[0]
    for i in range(1, len(raw)):
        current = out[i - 1]
        raw_delta = raw[i] - raw[i - 1]
        reduction = 0.0
        for thresh, rate in zip(MGMT_THRESHOLDS_FT, MGMT_RATE_REDUCTIONS_FT):
            if current <= thresh:
                reduction = rate  # thresholds ordered high->low; lowest crossed wins
        new_delta = raw_delta + reduction if raw_delta < 0 else raw_delta
        out[i] = max(current + new_delta, MGMT_FLOOR_FT)
    result = pd.Series(out, index=raw_trajectory.index)
    result.attrs = dict(raw_trajectory.attrs)
    result.attrs["management_applied"] = True
    return result
