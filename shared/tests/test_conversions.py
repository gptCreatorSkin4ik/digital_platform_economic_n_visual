"""Tests for conversion interval helpers."""

from __future__ import annotations

import math

from game_econ_lab.conversions import clopper_pearson_interval, point_rate, wilson_interval


def test_point_rate_nan_on_zero_denominator() -> None:
    """Zero denominator should return NaN."""
    assert math.isnan(point_rate(0, 0))


def test_wilson_interval_zero_trials_defaults_to_full_range() -> None:
    """Zero trials should preserve the full uncertainty range."""
    assert wilson_interval(0, 0) == (0.0, 1.0)


def test_clopper_pearson_handles_boundary_cases() -> None:
    """Exact interval should hit the boundaries for 0/n and n/n."""
    low_zero, high_zero = clopper_pearson_interval(0, 10)
    low_full, high_full = clopper_pearson_interval(10, 10)
    assert low_zero == 0.0
    assert 0.0 < high_zero < 0.5
    assert 0.5 < low_full < 1.0
    assert high_full == 1.0


def test_wilson_interval_is_symmetric_around_half() -> None:
    """A balanced case should center around 0.5."""
    lower, upper = wilson_interval(5, 10)
    assert lower < 0.5 < upper
    assert round(0.5 - lower, 3) == round(upper - 0.5, 3)
