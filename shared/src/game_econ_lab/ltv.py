"""Monte Carlo simulation helpers for LTV and ROI."""

from __future__ import annotations

import numpy as np


def simulate_ltv_roi(
    user_ltv: list[float] | np.ndarray,
    cpi: float = 1.25,
    n_simulations: int = 10_000,
    seed: int = 42,
) -> dict[str, float | list[float]]:
    """Simulate per-user LTV and derived ROI distribution from empirical data."""
    values = np.asarray(user_ltv, dtype=float)
    values = np.clip(values, 0.0, None)
    rng = np.random.default_rng(seed)

    if values.size == 0:
        ltv_samples = np.zeros(n_simulations)
    else:
        payer_mask = values > 0
        payer_rate = float(np.mean(payer_mask))
        payers = values[payer_mask]
        payer_log = np.log(np.clip(payers, 1e-9, None)) if payers.size else np.array([0.0])
        mean_log = float(np.mean(payer_log))
        std_log = float(np.std(payer_log)) if payers.size > 1 else 0.3

        sampled_is_payer = rng.random(n_simulations) < payer_rate
        sampled_positive = rng.lognormal(mean=mean_log, sigma=max(std_log, 0.1), size=n_simulations)
        ltv_samples = np.where(sampled_is_payer, sampled_positive, 0.0)

    roi_samples = np.where(cpi > 0, (ltv_samples - cpi) / cpi, 0.0)
    quantiles = np.quantile(ltv_samples, [0.1, 0.5, 0.9])

    return {
        "ltv_samples": ltv_samples.tolist(),
        "roi_samples": roi_samples.tolist(),
        "p10": float(quantiles[0]),
        "p50": float(quantiles[1]),
        "p90": float(quantiles[2]),
        "mean_ltv": float(np.mean(ltv_samples)),
        "mean_roi": float(np.mean(roi_samples)),
        "probability_ltv_gt_cpi": float(np.mean(ltv_samples > cpi)),
        "cpi": float(cpi),
        "seed": int(seed),
    }
