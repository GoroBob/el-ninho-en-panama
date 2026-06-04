"""
Tests for the Layer 1 analog trajectory sampler + management response (task 3).
"""

from __future__ import annotations

import numpy as np
import pytest

from panama_model.layers import trajectory as T
from panama_model.layers.trajectory import (
    DRY_SEASON_LEN,
    MGMT_FLOOR_FT,
    NoAnalogsError,
    apply_management_response,
    sample_trajectory,
)

R3_EVENTS = [1998, 2016, 2020, 2024]


@pytest.mark.parametrize("regime", ["R1", "R2", "R3"])
def test_sample_returns_valid_trajectory(regime: str) -> None:
    [s] = sample_trajectory(regime, 86.0, n_samples=1, random_state=0)
    assert len(s) == DRY_SEASON_LEN
    assert s.notna().all()
    assert s.attrs["regime"] == regime
    assert "analog_pool_size" in s.attrs


def test_r4_raises_no_analogs() -> None:
    with pytest.raises(NoAnalogsError):
        sample_trajectory("R4", 83.0, n_samples=1, random_state=0)


def test_n_samples_count() -> None:
    for n in (1, 5, 20):
        out = sample_trajectory("R1", 86.0, n_samples=n, random_state=1)
        assert len(out) == n


def test_starting_level_normalization() -> None:
    for regime, start in [("R1", 87.0), ("R2", 86.0), ("R3", 82.0)]:
        for s in sample_trajectory(regime, start, n_samples=5, random_state=2):
            assert abs(s.iloc[0] - start) < 1e-9


def test_small_sample_metadata_flag() -> None:
    [s2] = sample_trajectory("R2", 86.0, random_state=0)  # n=6
    [s3] = sample_trajectory("R3", 82.0, random_state=0)  # n=4
    assert s2.attrs["small_sample"] is True
    assert s3.attrs["small_sample"] is True
    [s1] = sample_trajectory("R1", 86.0, random_state=0)  # n=49
    assert s1.attrs["small_sample"] is False


def test_force_unexpected_crash_uses_2014_2019() -> None:
    out = sample_trajectory("R1", 86.0, n_samples=30, random_state=4, force_unexpected_crash=True)
    years = {s.attrs["analog_year"] for s in out}
    assert years.issubset({2014, 2019})
    assert years  # non-empty


def test_management_respects_floor() -> None:
    """Modified minimum is never more than 1.0 ft below 78.0 ft (i.e. >= 77.0)."""
    worst = 1e9
    for regime, start in [("R3", 81.8), ("R3", 84.1), ("R2", 86.0), ("R1", 86.5)]:
        for s in sample_trajectory(
            regime, start, n_samples=50, random_state=5, weight_by_similarity=True
        ):
            worst = min(worst, apply_management_response(s).min())
    assert worst >= MGMT_FLOOR_FT - 1.0  # 77.0
    assert worst >= MGMT_FLOOR_FT - 1e-9  # hard floor actually holds at 78.0


def test_management_preserves_day0_and_length() -> None:
    [s] = sample_trajectory("R3", 82.0, random_state=6, weight_by_similarity=True)
    m = apply_management_response(s)
    assert len(m) == len(s)
    assert abs(m.iloc[0] - s.iloc[0]) < 1e-9
    # Management can only slow declines -> modified level >= raw at every step.
    assert (m.to_numpy() >= s.to_numpy() - 1e-9).all()


@pytest.mark.parametrize("target", R3_EVENTS)
def test_loo_pipeline_rmse(target: int) -> None:
    """Leave-one-out: sample→manage ensemble mean within RMSE 2.5 ft of the event."""
    daily = T._load_daily()
    observed = T._analog_trajectory(target, daily).to_numpy()
    start = float(observed[0])
    samples = sample_trajectory(
        "R3",
        start,
        n_samples=400,
        random_state=7,
        weight_by_similarity=True,
        exclude_years=(target,),
    )
    modified = np.array([apply_management_response(s).to_numpy() for s in samples])
    ensemble_mean = modified.mean(axis=0)
    rmse = float(np.sqrt(np.mean((ensemble_mean - observed) ** 2)))
    assert rmse <= 2.5, f"{target} LOO RMSE {rmse:.2f} ft exceeds 2.5"
    assert abs(ensemble_mean.min() - observed.min()) <= 1.5
