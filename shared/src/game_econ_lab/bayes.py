"""Bayesian conversion helpers."""

from __future__ import annotations

import numpy as np
from scipy.stats import beta


def beta_posterior_params(
    successes: int,
    total: int,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
) -> tuple[float, float]:
    """Posterior parameters for Beta-Bernoulli model."""
    failures = max(total - successes, 0)
    return (alpha_prior + successes, beta_prior + failures)


def credible_interval(
    alpha_post: float,
    beta_post: float,
    credibility: float = 0.95,
) -> tuple[float, float]:
    """Return a central credible interval for a Beta posterior."""
    tail = (1 - credibility) / 2
    low, high = beta.ppf([tail, 1 - tail], alpha_post, beta_post)
    return float(low), float(high)


def prior_grid(
    alpha_prior: float,
    beta_prior: float,
    grid_size: int = 400,
) -> dict[str, list[float] | float]:
    """Return a discrete prior density over theta for plotting."""
    theta = np.linspace(1e-4, 1 - 1e-4, grid_size)
    density = beta.pdf(theta, alpha_prior, beta_prior)
    return {
        "theta": theta.tolist(),
        "density": density.tolist(),
        "alpha_prior": float(alpha_prior),
        "beta_prior": float(beta_prior),
    }


def posterior_grid(
    successes: int,
    total: int,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
    grid_size: int = 400,
) -> dict[str, list[float] | float]:
    """Return a discrete posterior density over theta."""
    alpha_post, beta_post = beta_posterior_params(successes, total, alpha_prior, beta_prior)
    theta = np.linspace(1e-4, 1 - 1e-4, grid_size)
    density = beta.pdf(theta, alpha_post, beta_post)
    ci_low, ci_high = credible_interval(alpha_post, beta_post)
    return {
        "theta": theta.tolist(),
        "density": density.tolist(),
        "alpha_post": float(alpha_post),
        "beta_post": float(beta_post),
        "mean": float(alpha_post / (alpha_post + beta_post)),
        "ci_low": ci_low,
        "ci_high": ci_high,
    }


def probability_superiority(
    successes_a: int,
    total_a: int,
    successes_b: int,
    total_b: int,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
    draws: int = 20_000,
    seed: int | None = 42,
) -> float:
    """Estimate P(theta_B > theta_A) via Monte Carlo."""
    rng = np.random.default_rng(seed)
    alpha_a, beta_a = beta_posterior_params(successes_a, total_a, alpha_prior, beta_prior)
    alpha_b, beta_b = beta_posterior_params(successes_b, total_b, alpha_prior, beta_prior)

    samples_a = rng.beta(alpha_a, beta_a, draws)
    samples_b = rng.beta(alpha_b, beta_b, draws)
    return float(np.mean(samples_b > samples_a))
