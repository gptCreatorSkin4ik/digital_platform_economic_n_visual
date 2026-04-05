"""Tests for inequality helpers."""

from __future__ import annotations

from game_econ_lab.inequality import gini_coefficient, lorenz_curve


def test_gini_zero_for_equal_distribution() -> None:
    """Equal spending should produce zero inequality."""
    assert gini_coefficient([5, 5, 5, 5]) == 0.0


def test_gini_for_single_spender_case() -> None:
    """A single spender among zeros should have a high but finite Gini."""
    assert round(gini_coefficient([0, 0, 10]), 3) == 0.667


def test_lorenz_curve_starts_and_ends_correctly() -> None:
    """Lorenz curve must anchor at the origin and terminate at one."""
    curve = lorenz_curve([1, 2, 3])
    assert curve["population_share"][0] == 0.0
    assert curve["income_share"][0] == 0.0
    assert curve["population_share"][-1] == 1.0
    assert curve["income_share"][-1] == 1.0
