"""
Tests for the Layer 1 Monte Carlo dry-season scenario engine (task 4).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from panama_model.scenarios.dry_season import (
    H2_ENSO_BRANCHES,
    NOAA_DJF_2026_27,
    run_scenarios,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
H1_SPEC = {"method": "drift_bootstrap", "anchor_level": 84.8}

EXPECTED_KEYS = {
    "horizon",
    "n_trials",
    "minimum",
    "days_below",
    "prob_cross",
    "prob_cross_severe_79",
    "implied_transit_day_reduction",
    "regime_breakdown",
    "starting_levels",
    "peak_oni",
    "minima",
    "ending_levels",
    "trajectories_subset",
}


def _h1(n=500, seed=0):
    return run_scenarios("2026-27", H1_SPEC, NOAA_DJF_2026_27, n_trials=n, random_state=seed)


def test_output_has_all_keys() -> None:
    out = _h1()
    assert EXPECTED_KEYS.issubset(out.keys())
    for q in ("p10", "p25", "p50", "p75", "p90", "mean"):
        assert q in out["minimum"]


def test_n_trials_matches() -> None:
    for n in (200, 750):
        out = _h1(n=n)
        assert out["n_trials"] == n
        assert len(out["minima"]) == n
        assert len(out["starting_levels"]) == n


def test_no_trial_stays_above_88() -> None:
    """Every dry season draws the lake below 88 ft -> P(min>=88) ~ 0."""
    out = _h1(n=1000)
    assert (out["minima"] >= 88.0).mean() < 0.01


def test_floor_enforced_below_75_zero() -> None:
    """Hard 78 ft floor -> nothing drops below 75 ft."""
    out = _h1(n=1000)
    assert (out["minima"] < 75.0).mean() == 0.0
    assert out["minima"].min() >= out["floor_ft"] - 1e-9


def test_horizon2_starts_from_h1_endings_plus_drift() -> None:
    """H2 starting levels = H1 ending levels + an Apr-Dec drift delta (not copy)."""
    h1 = _h1(n=400, seed=1)
    h2 = run_scenarios(
        "2027-28",
        {"method": "paired_feedback", "prior_ending_levels": h1["ending_levels"]},
        H2_ENSO_BRANCHES,
        random_state=2,
    )
    drift = np.array(
        json.loads((REPO_ROOT / "data/processed/apr_to_dec_drift.json").read_text())[
            "empirical_deltas_ft"
        ]
    )
    diffs = h2["starting_levels"] - h1["ending_levels"]
    # Each diff must be an actual empirical refill delta (within float tolerance).
    assert diffs.min() >= drift.min() - 1e-6
    assert diffs.max() <= drift.max() + 1e-6
    # Not a naive copy: mean refill is clearly positive (~ +3.3 ft).
    assert diffs.mean() > 1.5
    assert abs(diffs.mean() - drift.mean()) < 0.6


def test_input_distribution_matters() -> None:
    """Very different starting levels -> materially different minima."""
    high = run_scenarios(
        "x", {"method": "fixed", "level": 87.5}, NOAA_DJF_2026_27, n_trials=600, random_state=3
    )
    low = run_scenarios(
        "x", {"method": "fixed", "level": 82.5}, NOAA_DJF_2026_27, n_trials=600, random_state=3
    )
    assert high["minimum"]["p50"] - low["minimum"]["p50"] > 2.0


def test_r3_minima_are_bimodal() -> None:
    """R3 minima are bimodal (Super-driven ~78-79 vs carryover ~80).

    H1's real forecast contains ~no R3 (the high projected start precludes it).
    Bimodality emerges across an R3 ensemble whose starts SPAN the sub-type range
    (~81.8 ft carryover analogs to ~84.1 ft Super analogs) — as horizon 2 does.
    Similarity-weighting then routes each trial to its nearest sub-type.
    """
    rng = np.random.default_rng(11)
    starts = rng.uniform(81.6, 84.4, 2500)  # spans both R3 sub-type start regions
    out = run_scenarios(
        "r3-probe",
        {"method": "samples", "levels": starts},
        {"Strong": 0.5, "Super": 0.5},  # El Niño + low start -> R3
        random_state=5,
    )
    r3 = out["minima"][out["regime_of_trial"] == "R3"]
    assert len(r3) > 200, "expected an R3-dominated ensemble"
    # Two modes either side of ~79.5 ft, each with substantial mass (not unimodal).
    super_mode = (r3 < 79.5).mean()
    carry_mode = (r3 >= 79.5).mean()
    assert super_mode > 0.15 and carry_mode > 0.15, (super_mode, carry_mode)


def test_probabilities_in_unit_interval() -> None:
    out = _h1(n=500)
    for p in out["prob_cross"].values():
        assert 0.0 <= p <= 1.0
    assert 0.0 <= out["prob_cross_severe_79"] <= 1.0
    assert abs(sum(out["regime_breakdown"].values()) - 1.0) < 1e-6
