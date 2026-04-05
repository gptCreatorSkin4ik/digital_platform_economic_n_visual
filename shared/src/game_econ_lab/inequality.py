"""Inequality metrics for monetization."""

from __future__ import annotations

import numpy as np


def lorenz_curve(values: list[float] | np.ndarray) -> dict[str, list[float]]:
    """Return Lorenz curve coordinates for non-negative values."""
    arr = np.asarray(values, dtype=float)
    arr = np.clip(arr, 0.0, None)

    if arr.size == 0:
        return {"population_share": [0.0, 1.0], "income_share": [0.0, 1.0]}

    arr = np.sort(arr)
    cumulative = np.cumsum(arr)
    total = cumulative[-1]

    population_share = np.linspace(0.0, 1.0, arr.size + 1)
    if total <= 0:
        income_share = np.zeros(arr.size + 1)
        income_share[-1] = 1.0
    else:
        income_share = np.concatenate([[0.0], cumulative / total])

    return {
        "population_share": population_share.tolist(),
        "income_share": income_share.tolist(),
    }


def gini_coefficient(values: list[float] | np.ndarray) -> float:
    """Return the Gini coefficient for a non-negative distribution."""
    arr = np.asarray(values, dtype=float)
    arr = np.clip(arr, 0.0, None)

    if arr.size == 0:
        return 0.0

    if np.allclose(arr, 0.0):
        return 0.0

    arr = np.sort(arr)
    n = arr.size
    index = np.arange(1, n + 1)
    numerator = np.sum((2 * index - n - 1) * arr)
    denominator = n * np.sum(arr)
    return float(numerator / denominator)
