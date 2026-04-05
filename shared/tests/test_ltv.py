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


def test_simulation_contains_forecast_sensitivity_and_recommendation() -> None:
    """Extended report should include actionable forecast payloads."""
    report = simulate_ltv_roi([0.2, 0.5, 2.0, 4.5, 7.0], cpi=1.1, n_simulations=1500, seed=4)
    assert "recommendation" in report
    assert "cpi_sensitivity" in report
    assert "forecast_curve" in report
    assert report["recommendation"]["action"] in {"scale", "test", "hold"}
    assert len(report["cpi_sensitivity"]["cpi"]) == len(
        report["cpi_sensitivity"]["probability_break_even"]
    )
    assert len(report["forecast_curve"]["timeline"]) == len(report["forecast_curve"]["mean"])
