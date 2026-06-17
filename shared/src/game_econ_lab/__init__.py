"""Shared analytics toolkit for the Game Economy Lab."""

from .bayes import beta_posterior_params, posterior_grid, probability_superiority
from .conversions import (
    clopper_pearson_interval,
    compare_rates_noise,
    point_rate,
    wilson_interval,
)
from .flows import prepare_sankey_links
from .inequality import gini_coefficient, lorenz_curve
from .ltv import simulate_ltv_roi
from .retention import classical_retention, kaplan_meier_curve, survival_retention_points

__all__ = [
    "beta_posterior_params",
    "posterior_grid",
    "probability_superiority",
    "point_rate",
    "wilson_interval",
    "clopper_pearson_interval",
    "compare_rates_noise",
    "prepare_sankey_links",
    "lorenz_curve",
    "gini_coefficient",
    "simulate_ltv_roi",
    "kaplan_meier_curve",
    "survival_retention_points",
    "classical_retention",
]
