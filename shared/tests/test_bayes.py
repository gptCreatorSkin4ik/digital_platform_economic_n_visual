"""Tests for Bayesian helpers."""

from __future__ import annotations

import numpy as np
from game_econ_lab.bayes import posterior_grid, prior_grid


def test_prior_grid_handles_small_shape_parameters_without_inf() -> None:
    """Prior density should be finite on an edge-safe grid."""
    prior = prior_grid(alpha_prior=0.1, beta_prior=0.1, grid_size=400)
    assert np.isfinite(prior["density"]).all()


def test_posterior_grid_contains_credible_interval_bounds() -> None:
    """Posterior payload should expose 95% credible interval bounds."""
    posterior = posterior_grid(successes=12, total=50, alpha_prior=1.5, beta_prior=2.0)
    assert "ci_low" in posterior
    assert "ci_high" in posterior
    assert 0 <= posterior["ci_low"] <= posterior["ci_high"] <= 1
