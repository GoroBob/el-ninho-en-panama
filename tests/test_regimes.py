"""
Tests for the Layer 1 regime classifier (task 2).

Covers the named historical events, the buffer-zone / ONI-boundary behaviour,
input validity (valid label or None), and the unexpected-crash flag.
"""

from __future__ import annotations

import math

import pytest

from panama_model.layers import regimes
from panama_model.layers.regimes import classify_regime, is_unexpected_crash

# (prior_dec1_level_ft, peak_oni, expected_regime) for the named anchors.
# R3 low-start cut = 84.5 (accepted task-2 revision): 1998/2016 (start 84.11) -> R3.
NAMED_EVENTS = [
    (1973, 86.12, 2.12, "R2"),  # protected Super (full starting pool)
    (1983, 86.42, 2.23, "R2"),
    (1998, 84.11, 2.40, "R3"),  # catastrophic, sub-84.5 start
    (2016, 84.11, 2.75, "R3"),  # catastrophic, sub-84.5 start
    (2020, 82.70, 0.66, "R3"),  # compounded crash (low start)
    (2024, 81.81, 2.06, "R3"),  # compounded crash (low start)
]


@pytest.mark.parametrize("year,dec1,oni,expected", NAMED_EVENTS)
def test_named_events_classify(year: int, dec1: float, oni: float, expected: str) -> None:
    assert classify_regime(dec1, oni) == expected, f"{year} misclassified"


def test_catastrophic_events_are_r3() -> None:
    """The four catastrophic dry seasons land in R3 under the 84.5 cut."""
    for dec1, oni in {(84.11, 2.40), (84.11, 2.75), (82.70, 0.66), (81.81, 2.06)}:
        assert classify_regime(dec1, oni) == "R3"


def test_1973_protected_super_is_r2() -> None:
    assert classify_regime(86.12, 2.12) == "R2"


def test_unexpected_crash_flag_for_2014_and_2019() -> None:
    # Both are R1 (high start, mild ENSO) that nonetheless crashed below 82 ft.
    assert classify_regime(85.89, 0.15) == "R1"
    assert is_unexpected_crash("R1", 81.52) is True  # 2014
    assert classify_regime(88.47, 0.97) == "R1"
    assert is_unexpected_crash("R1", 80.73) is True  # 2019
    # A buffered R1 that did NOT crash is not flagged.
    assert is_unexpected_crash("R1", 84.0) is False
    # Crashes in other regimes are expected, not "unexpected".
    assert is_unexpected_crash("R3", 78.0) is False


def test_low_start_boundary_845() -> None:
    """84.5 ft is the low/high divide: <84.5 is low-start (R3/R4)."""
    assert classify_regime(84.49, 0.6) == "R3"
    assert classify_regime(84.49, 0.4) == "R4"
    assert classify_regime(84.5, 0.6) == "R1"  # 84.5 is high-start (buffer), mild ENSO
    assert classify_regime(84.5, 1.6) == "R2"


def test_buffer_zone_845_to_85() -> None:
    """[84.5,85) classifies by ONI only (R1 if <1.5 else R2)."""
    assert classify_regime(84.7, 1.49) == "R1"
    assert classify_regime(84.7, 1.5) == "R2"
    assert classify_regime(84.99, 2.5) == "R2"


def test_oni_boundaries() -> None:
    """ONI exactly at 0.5 and 1.5 use >= (inclusive) semantics."""
    assert classify_regime(83.0, 0.5) == "R3"  # >=0.5 El Niño
    assert classify_regime(83.0, 0.49) == "R4"  # neutral/La Niña
    assert classify_regime(86.0, 1.5) == "R2"  # >=1.5 strong
    assert classify_regime(86.0, 1.49) == "R1"


def test_missing_inputs_return_none() -> None:
    assert classify_regime(None, 1.0) is None
    assert classify_regime(86.0, None) is None
    assert classify_regime(float("nan"), 1.0) is None
    assert classify_regime(86.0, float("nan")) is None


def test_returns_valid_label_for_plausible_inputs() -> None:
    """Any finite (level, oni) maps to exactly one of the four regimes."""
    for dec1 in [78, 81.5, 83.9, 84.0, 84.5, 85.0, 86.5, 89]:
        for oni in [-1.5, -0.5, 0.0, 0.49, 0.5, 1.0, 1.49, 1.5, 2.0, 3.0]:
            assert classify_regime(float(dec1), float(oni)) in {"R1", "R2", "R3", "R4"}


def test_calibration_constants_sane() -> None:
    assert 0.0 < regimes.UNEXPECTED_CRASH_PROBABILITY < 0.2
    assert regimes.AUG5_TO_DEC1_DRIFT_MEAN_FT > 0  # lake fills Aug->Dec
    assert regimes.ONI_RONI_CORRELATION >= 0.95
    assert not math.isnan(regimes.AUG5_TO_DEC1_DRIFT_STD_FT)
