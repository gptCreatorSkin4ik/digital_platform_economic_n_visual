"""Tests for Monte Carlo LTV helpers."""

from __future__ import annotations

from game_econ_lab.ltv import simulate_ltv_roi


def test_simulation_reproducible_by_seed() -> None:
    """The same seed should reproduce the same Monte Carlo outputs."""
    values = [0.0, 0.0, 1.2, 2.5, 7.0, 12.0]
    first = simulate_ltv_roi(values, cpi=1.25, n_simulations=2000, seed=7)
    second = simulate_ltv_roi(values, cpi=1.25, n_simulations=2000, seed=7)
    assert first["p50"] == second["p50"]
    assert first["p90"] == second["p90"]
    assert first["ltv_samples"][:10] == second["ltv_samples"][:10]
