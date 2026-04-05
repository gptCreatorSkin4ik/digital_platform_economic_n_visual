"""Monte Carlo simulation helpers for LTV and ROI."""

from __future__ import annotations

import numpy as np

DEFAULT_MATURITY_CURVE = {
    "timeline": [0, 3, 7, 14, 21, 30, 45, 60, 90],
    "cumulative_share": [0.05, 0.14, 0.27, 0.43, 0.57, 0.69, 0.81, 0.90, 1.0],
}


def _normalize_maturity_curve(
    maturity_curve: dict[str, list[float]] | None,
) -> tuple[np.ndarray, np.ndarray]:
    """Return normalized cumulative maturity shares."""
    curve = maturity_curve or DEFAULT_MATURITY_CURVE
    timeline = np.asarray(curve["timeline"], dtype=int)
    shares = np.asarray(curve["cumulative_share"], dtype=float)
    shares = np.clip(shares, 0.0, None)
    if shares.size == 0 or timeline.size == 0:
        timeline = np.asarray(DEFAULT_MATURITY_CURVE["timeline"], dtype=int)
        shares = np.asarray(DEFAULT_MATURITY_CURVE["cumulative_share"], dtype=float)
    max_share = float(np.max(shares)) if shares.size else 1.0
    normalized = shares / max(max_share, 1e-9)
    normalized = np.maximum.accumulate(np.clip(normalized, 0.0, 1.0))
    return timeline, normalized


def _build_recommendation(
    probability_ltv_gt_cpi: float,
    mean_roi: float,
    payback_d30: float,
) -> dict[str, str]:
    """Build action recommendation from break-even signals."""
    if probability_ltv_gt_cpi >= 0.70 and mean_roi >= 0.15:
        return {
            "action": "scale",
            "label": "Scale acquisition",
            "rationale": (
                "Окупаемость устойчива: высокая вероятность LTV > CPI и сильный mean ROI. "
                "Можно масштабировать закупку с контролем качества трафика."
            ),
        }
    if probability_ltv_gt_cpi >= 0.35 or mean_roi >= 0.05 or payback_d30 >= 0.35:
        return {
            "action": "test",
            "label": "Run controlled tests",
            "rationale": (
                "Сигнал умеренный: часть симуляций окупается, но риск хвоста заметен. "
                "Лучше расширяться через лимитированные тесты и креативные итерации."
            ),
        }
    return {
        "action": "hold",
        "label": "Hold spend",
        "rationale": (
            "Текущая экономика слабая: вероятность окупаемости и ROI недостаточны. "
            "Рекомендуется удержать бюджет до улучшения продукта или CPI-каналов."
        ),
    }


def simulate_ltv_roi(
    user_ltv: list[float] | np.ndarray,
    cpi: float = 1.25,
    n_simulations: int = 10_000,
    seed: int = 42,
    maturity_curve: dict[str, list[float]] | None = None,
) -> dict[str, float | list[float] | dict[str, object]]:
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

    timeline, cumulative_share = _normalize_maturity_curve(maturity_curve)
    forecast_matrix = np.outer(ltv_samples, cumulative_share)
    forecast_curve = {
        "timeline": timeline.astype(int).tolist(),
        "p10": np.quantile(forecast_matrix, 0.1, axis=0).tolist(),
        "p50": np.quantile(forecast_matrix, 0.5, axis=0).tolist(),
        "p90": np.quantile(forecast_matrix, 0.9, axis=0).tolist(),
        "mean": np.mean(forecast_matrix, axis=0).tolist(),
        "payback_probability": np.mean(forecast_matrix >= cpi, axis=0).tolist(),
    }

    max_cpi = max(float(np.quantile(ltv_samples, 0.95) * 1.35), cpi * 1.4, 0.5)
    min_cpi = max(min(cpi * 0.5, np.quantile(ltv_samples, 0.05)), 0.05)
    cpi_grid = np.linspace(min_cpi, max_cpi, 21)
    probability_break_even = np.array([np.mean(ltv_samples > cpi_value) for cpi_value in cpi_grid])
    mean_roi_grid = np.array(
        [np.mean((ltv_samples - cpi_value) / cpi_value) for cpi_value in cpi_grid]
    )
    cpi_sensitivity = {
        "cpi": cpi_grid.tolist(),
        "probability_break_even": probability_break_even.tolist(),
        "mean_roi": mean_roi_grid.tolist(),
    }

    try:
        idx_d30 = forecast_curve["timeline"].index(30)
    except ValueError:
        idx_d30 = min(
            range(len(forecast_curve["timeline"])),
            key=lambda idx: abs(forecast_curve["timeline"][idx] - 30),
        )
    payback_d30 = float(forecast_curve["payback_probability"][idx_d30])

    probability_ltv_gt_cpi = float(np.mean(ltv_samples > cpi))
    mean_roi = float(np.mean(roi_samples))
    recommendation = _build_recommendation(probability_ltv_gt_cpi, mean_roi, payback_d30)

    return {
        "ltv_samples": ltv_samples.tolist(),
        "roi_samples": roi_samples.tolist(),
        "p10": float(quantiles[0]),
        "p50": float(quantiles[1]),
        "p90": float(quantiles[2]),
        "mean_ltv": float(np.mean(ltv_samples)),
        "mean_roi": mean_roi,
        "probability_ltv_gt_cpi": probability_ltv_gt_cpi,
        "cpi": float(cpi),
        "seed": int(seed),
        "forecast_curve": forecast_curve,
        "cpi_sensitivity": cpi_sensitivity,
        "recommendation": recommendation,
    }
