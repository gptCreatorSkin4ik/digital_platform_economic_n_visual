"""Frequentist conversion metrics."""

from __future__ import annotations

from math import sqrt

from scipy.stats import beta, norm


def point_rate(successes: int, total: int) -> float:
    """Return the point estimate for a binomial rate."""
    if total <= 0:
        return float("nan")
    return successes / total


def wilson_interval(successes: int, total: int, confidence: float = 0.95) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if total <= 0:
        return (0.0, 1.0)

    rate = point_rate(successes, total)
    z = norm.ppf(0.5 + confidence / 2)
    denominator = 1 + (z**2) / total
    center = rate + (z**2) / (2 * total)
    margin = z * sqrt((rate * (1 - rate) + (z**2) / (4 * total)) / total)

    lower = max(0.0, (center - margin) / denominator)
    upper = min(1.0, (center + margin) / denominator)
    return (lower, upper)


def clopper_pearson_interval(
    successes: int,
    total: int,
    confidence: float = 0.95,
) -> tuple[float, float]:
    """Exact Clopper-Pearson interval."""
    if total <= 0:
        return (0.0, 1.0)

    alpha = 1 - confidence
    if successes <= 0:
        lower = 0.0
    else:
        lower = beta.ppf(alpha / 2, successes, total - successes + 1)

    if successes >= total:
        upper = 1.0
    else:
        upper = beta.ppf(1 - alpha / 2, successes + 1, total - successes)

    return (float(lower), float(upper))


def compare_rates_noise(
    successes_a: int,
    total_a: int,
    successes_b: int,
    total_b: int,
) -> dict[str, float]:
    """Compare two rates and return difference plus an uncertainty proxy."""
    rate_a = point_rate(successes_a, total_a)
    rate_b = point_rate(successes_b, total_b)

    if total_a <= 0 or total_b <= 0:
        return {
            "rate_a": rate_a,
            "rate_b": rate_b,
            "difference": float("nan"),
            "noise": float("nan"),
            "z_score": float("nan"),
        }

    variance = (rate_a * (1 - rate_a) / total_a) + (rate_b * (1 - rate_b) / total_b)
    noise = sqrt(max(variance, 0.0))
    difference = rate_b - rate_a
    z_score = difference / noise if noise > 0 else float("inf")

    return {
        "rate_a": rate_a,
        "rate_b": rate_b,
        "difference": difference,
        "noise": noise,
        "z_score": z_score,
    }
