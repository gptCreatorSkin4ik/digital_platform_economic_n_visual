"""Retention and survival analysis helpers."""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


def kaplan_meier_curve(
    durations: Iterable[float],
    event_observed: Iterable[int],
) -> pd.DataFrame:
    """Compute a Kaplan-Meier survival curve from durations and censor flags."""
    frame = pd.DataFrame(
        {
            "duration": pd.Series(list(durations), dtype="float64"),
            "event_observed": pd.Series(list(event_observed), dtype="int64"),
        }
    ).sort_values("duration")

    if frame.empty:
        return pd.DataFrame(
            columns=["timeline", "at_risk", "events", "censored", "survival", "hazard_proxy"]
        )

    grouped = (
        frame.groupby("duration", as_index=False)
        .agg(events=("event_observed", "sum"), count=("event_observed", "size"))
        .sort_values("duration")
    )
    grouped["censored"] = grouped["count"] - grouped["events"]

    total = len(frame)
    at_risk = total
    survival = 1.0
    rows: list[dict[str, float]] = []

    for _, row in grouped.iterrows():
        events = int(row["events"])
        censored = int(row["censored"])
        timeline = float(row["duration"])
        hazard_proxy = (events / at_risk) if at_risk else 0.0
        if at_risk and events:
            survival *= 1 - (events / at_risk)
        rows.append(
            {
                "timeline": timeline,
                "at_risk": at_risk,
                "events": events,
                "censored": censored,
                "survival": survival,
                "hazard_proxy": hazard_proxy,
            }
        )
        at_risk -= events + censored

    return pd.DataFrame(rows)


def survival_retention_points(
    survival_curve: pd.DataFrame,
    checkpoints: Iterable[int] = (1, 7, 30),
) -> dict[int, float]:
    """Extract retention values from a Kaplan-Meier curve at the given checkpoints."""
    if survival_curve.empty:
        return {int(checkpoint): float("nan") for checkpoint in checkpoints}

    values: dict[int, float] = {}
    curve = survival_curve.sort_values("timeline")

    for checkpoint in checkpoints:
        eligible = curve[curve["timeline"] <= checkpoint]
        values[int(checkpoint)] = (
            float(eligible["survival"].iloc[-1]) if not eligible.empty else 1.0
        )

    return values


def classical_retention(
    session_days: Iterable[int],
    checkpoints: Iterable[int] = (1, 7, 30),
    denominator: int | None = None,
) -> dict[int, float]:
    """Classical exact-day retention based on activity on the target day."""
    days = pd.Series(list(session_days), dtype="Int64")
    values: dict[int, float] = {}
    total_users = denominator if denominator is not None else len(days)
    if total_users <= 0:
        return {int(checkpoint): float("nan") for checkpoint in checkpoints}

    for checkpoint in checkpoints:
        values[int(checkpoint)] = float((days == checkpoint).sum() / total_users)

    return values
