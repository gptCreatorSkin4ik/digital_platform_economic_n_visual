"""Tests for retention helpers."""

from __future__ import annotations

from game_econ_lab.retention import (
    classical_retention,
    kaplan_meier_curve,
    survival_retention_points,
)


def test_kaplan_meier_with_censoring_small_example() -> None:
    """A small censored example should match the hand-computed survival curve."""
    durations = [1, 2, 2, 3]
    observed = [1, 1, 0, 1]
    curve = kaplan_meier_curve(durations, observed)

    assert curve["survival"].round(3).tolist() == [0.75, 0.5, 0.0]
    assert survival_retention_points(curve, checkpoints=(1, 2, 3)) == {1: 0.75, 2: 0.5, 3: 0.0}


def test_classical_retention_uses_total_users_as_denominator() -> None:
    """Exact day retention should divide by user count rather than number of session rows."""
    values = classical_retention([0, 1, 1, 7], checkpoints=(1, 7), denominator=3)
    assert values == {1: 2 / 3, 7: 1 / 3}
