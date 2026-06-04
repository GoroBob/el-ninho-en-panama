"""
Layer 1 (rebuild) — Monte Carlo **dry-season scenario engine** (task 4).

Ties together the regime classifier (task 2) and the analog trajectory sampler +
management response (task 3) into a Monte Carlo that produces two-horizon Gatún
dry-season forecasts (2026-27 and 2027-28) with explicit uncertainty.

Per trial: sample a 1-Dec starting level, sample a peak ONI (NOAA RONI categories
+ RONI→ONI offset for horizon 1; a 3-branch assumption for horizon 2), classify
the regime, roll the residual unexpected-crash, sample + manage a trajectory, and
record the minimum, days below thresholds, ending level, and regime.

Does NOT build Layer 2/3 — the "implied transit-day reduction" is a provisional
placeholder for handoff. The old linear ``enso_to_lake`` model is deprecated by
this engine (kept for reference until the article ships).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from panama_model.layers import regimes
from panama_model.layers.trajectory import (
    MGMT_FLOOR_FT,
    NoAnalogsError,
    apply_management_response,
    sample_trajectory,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
AUG_DEC_DRIFT_JSON = REPO_ROOT / "data" / "processed" / "aug_to_dec_drift.json"
APR_DEC_DRIFT_JSON = REPO_ROOT / "data" / "processed" / "apr_to_dec_drift.json"

THRESHOLDS_FT = (83.0, 81.5, 80.0, 79.0)
SEVERE_THRESHOLD_FT = 79.0

# Per-category ENSO peak sampling ranges. RONI categories (horizon 1, NOAA) get
# the RONI→ONI offset; the horizon-2 branches are sampled directly in ONI.
ENSO_CATEGORIES = {
    "Neutral": {"range": (-0.5, 0.5), "roni": True},
    "Weak": {"range": (0.5, 1.0), "roni": True},
    "Moderate": {"range": (1.0, 1.5), "roni": True},
    "Strong": {"range": (1.5, 2.0), "roni": True},
    "Super": {"range": (2.0, 3.0), "roni": True},
    "ElNino_persist": {"range": (1.0, 3.0), "roni": False},
    "Neutral_follows": {"range": (-0.5, 0.5), "roni": False},
    "LaNina_follows": {"range": (-2.0, -0.5), "roni": False},
}

# NOAA DJF 2026-27 RONI-category probabilities (task 1).
NOAA_DJF_2026_27 = {"Neutral": 0.04, "Weak": 0.11, "Moderate": 0.25, "Strong": 0.29, "Super": 0.31}

# Horizon-2 (2027-28) ENSO branch weights — a NON-NOAA, max-entropy assumption.
H2_ENSO_BRANCHES = {"ElNino_persist": 0.33, "Neutral_follows": 0.34, "LaNina_follows": 0.33}

# Provisional transit-day-reduction placeholder (Layer 3 will replace this):
# rough draft-restriction sensitivity, ~1 transit-day-equivalent lost per foot
# below 82 ft. Crude, for handoff only.
TRANSIT_REDUCTION_PER_FT_BELOW_82 = 1.0


def roni_to_oni_offset(roni: float) -> float:
    """Approximate RONI→ONI offset (task 2): ~0 at neutral, ~+0.5 near Super.

    Ramps 0→0.2 over RONI [-0.5, 0.5] and 0.2→0.5 over [0.5, 2.0]; flat 0.5 above.
    """
    if roni < 0.5:
        return 0.2 * float(np.clip((roni + 0.5) / 1.0, 0.0, 1.0))
    return 0.2 + 0.3 * float(np.clip((roni - 0.5) / 1.5, 0.0, 1.0))


def _load_drift(path: Path) -> np.ndarray:
    return np.array(json.loads(path.read_text())["empirical_deltas_ft"], dtype=float)


def _sample_starting_levels(spec: dict, n: int, rng: np.random.Generator) -> np.ndarray:
    """Sample n starting (1-Dec) levels per the starting-level spec.

    Supported ``method`` values:
      - "drift_bootstrap": anchor_level + bootstrap(aug_to_dec drift). Optional
        ``percentile_shift`` uses a fixed drift percentile (sensitivity case).
      - "paired_feedback": prior_ending_levels[i] + bootstrap(apr_to_dec drift)
        (horizon-2 feedback; n is forced to len(prior_ending_levels)).
      - "fixed": constant ``level``.
    """
    method = spec["method"]
    if method == "drift_bootstrap":
        drift = _load_drift(AUG_DEC_DRIFT_JSON)
        if "percentile_shift" in spec:
            d = np.full(n, float(np.percentile(drift, spec["percentile_shift"])))
        else:
            d = rng.choice(drift, size=n)
        return float(spec["anchor_level"]) + d
    if method == "paired_feedback":
        ending = np.asarray(spec["prior_ending_levels"], dtype=float)
        refill = _load_drift(APR_DEC_DRIFT_JSON)
        return ending + rng.choice(refill, size=len(ending))
    if method == "fixed":
        return np.full(n, float(spec["level"]))
    if method == "samples":
        return np.asarray(spec["levels"], dtype=float)
    raise ValueError(f"Unknown starting-level method '{method}'")


def _sample_peak_oni(enso_dist: dict, n: int, rng: np.random.Generator) -> np.ndarray:
    """Sample n peak-ONI values from category probabilities + per-category ranges."""
    cats = list(enso_dist.keys())
    probs = np.array([enso_dist[c] for c in cats], dtype=float)
    probs = probs / probs.sum()
    drawn = rng.choice(len(cats), size=n, p=probs)
    out = np.empty(n)
    for i, ci in enumerate(drawn):
        cat = cats[ci]
        lo, hi = ENSO_CATEGORIES[cat]["range"]
        val = rng.uniform(lo, hi)
        if ENSO_CATEGORIES[cat]["roni"]:
            val = val + roni_to_oni_offset(val)  # RONI -> ONI
        out[i] = val
    return out


def _simulate_trial(
    start: float, peak_oni: float, rng: np.random.Generator
) -> tuple[np.ndarray, str]:
    """Run one trial -> (modified daily trajectory array, regime-of-occurrence)."""
    regime = regimes.classify_regime(start, peak_oni)
    seed = int(rng.integers(0, 2**31 - 1))

    # Residual unexpected-crash: only the high-start "should-be-safe" regimes
    # (R1/R2) carry the rainfall-driven surprise (calibrated on R1 in task 2).
    if regime in ("R1", "R2") and rng.random() < regimes.UNEXPECTED_CRASH_PROBABILITY:
        traj = sample_trajectory("R1", start, random_state=seed, force_unexpected_crash=True)[0]
        return apply_management_response(traj).to_numpy(), "unexpected_crash"

    if regime == "R4":
        # No R4 analogs. Documented fallback: R4 = routine dynamics from a depleted
        # start, so use the R1 (routine) drawdown shape from the low start. This is
        # NOT an R1/R3 interpolation — it is R1's shape at the R4 starting level.
        traj = sample_trajectory("R1", start, random_state=seed, weight_by_similarity=True)[0]
        return apply_management_response(traj).to_numpy(), "R4_fallback_R1"

    traj = sample_trajectory(regime, start, random_state=seed, weight_by_similarity=True)[0]
    return apply_management_response(traj).to_numpy(), regime


def _summarize(trajectories: np.ndarray) -> dict:
    """Aggregate the ensemble of modified daily trajectories into output stats."""
    minima = trajectories.min(axis=1)
    ending = trajectories[:, -1]
    pct = lambda a, q: float(np.percentile(a, q))  # noqa: E731
    days_below = {t: (trajectories < t).sum(axis=1) for t in THRESHOLDS_FT}
    # Provisional transit-day reduction (placeholder for Layer 3).
    deficit = np.maximum(82.0 - minima, 0.0) * TRANSIT_REDUCTION_PER_FT_BELOW_82
    return {
        "minimum": {
            "p10": pct(minima, 10),
            "p25": pct(minima, 25),
            "p50": pct(minima, 50),
            "p75": pct(minima, 75),
            "p90": pct(minima, 90),
            "mean": float(minima.mean()),
        },
        "days_below": {
            str(t): {"mean": float(d.mean()), "p90": pct(d, 90)} for t, d in days_below.items()
        },
        "prob_cross": {str(t): float((minima < t).mean()) for t in THRESHOLDS_FT},
        "prob_cross_severe_79": float((minima < SEVERE_THRESHOLD_FT).mean()),
        "implied_transit_day_reduction": {
            "mean": float(deficit.mean()),
            "worst": float(deficit.max()),
            "note": "PROVISIONAL placeholder; Layer 3 will replace this.",
        },
        "_minima": minima,
        "_ending": ending,
    }


def run_scenarios(
    horizon: str,
    starting_level_distribution: dict,
    enso_probability_distribution: dict,
    n_trials: int = 1000,
    random_state: int | None = None,
) -> dict:
    """Run the Monte Carlo dry-season scenario engine for one horizon.

    Args:
        horizon: "2026-27" or "2027-28" (label only).
        starting_level_distribution: spec for :func:`_sample_starting_levels`.
        enso_probability_distribution: {category: probability} over
            :data:`ENSO_CATEGORIES`.
        n_trials: Monte Carlo trials (ignored for "paired_feedback", which uses
            len(prior_ending_levels)).
        random_state: seed.

    Returns:
        Dict with: ``horizon``, ``n_trials``, ``minimum`` distribution,
        ``days_below``, ``prob_cross``, ``prob_cross_severe_79``,
        ``implied_transit_day_reduction``, ``regime_breakdown``,
        ``starting_levels``, ``peak_oni``, ``ending_levels``, ``minima``, and a
        downsampled ``trajectories_subset`` (<=200) for plotting.
    """
    rng = np.random.default_rng(random_state)

    starts = _sample_starting_levels(starting_level_distribution, n_trials, rng)
    n = len(starts)
    onis = _sample_peak_oni(enso_probability_distribution, n, rng)

    trajs = np.empty((n, 151))
    regime_of = []
    for i in range(n):
        try:
            traj, reg = _simulate_trial(starts[i], onis[i], rng)
        except NoAnalogsError:
            # Defensive: should not occur given the R4 fallback above.
            traj = sample_trajectory(
                "R1", starts[i], random_state=int(rng.integers(0, 2**31 - 1))
            )[0]
            traj = apply_management_response(traj).to_numpy()
            reg = "R1_defensive_fallback"
        trajs[i] = traj
        regime_of.append(reg)

    summary = _summarize(trajs)
    regime_of = np.array(regime_of)
    breakdown = {r: float((regime_of == r).mean()) for r in sorted(set(regime_of))}

    sub_idx = rng.choice(n, size=min(200, n), replace=False)
    return {
        "horizon": horizon,
        "n_trials": n,
        "minimum": summary["minimum"],
        "days_below": summary["days_below"],
        "prob_cross": summary["prob_cross"],
        "prob_cross_severe_79": summary["prob_cross_severe_79"],
        "implied_transit_day_reduction": summary["implied_transit_day_reduction"],
        "regime_breakdown": breakdown,
        "regime_of_trial": regime_of,
        "starting_levels": starts,
        "peak_oni": onis,
        "minima": summary["_minima"],
        "ending_levels": summary["_ending"],
        "trajectories_subset": trajs[sub_idx],
        "floor_ft": MGMT_FLOOR_FT,
    }
