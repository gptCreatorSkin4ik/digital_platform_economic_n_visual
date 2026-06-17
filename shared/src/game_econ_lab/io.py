"""Data loading and high-level summary helpers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .bayes import posterior_grid, probability_superiority
from .conversions import clopper_pearson_interval, compare_rates_noise, point_rate, wilson_interval
from .flows import prepare_sankey_links
from .inequality import gini_coefficient, lorenz_curve
from .ltv import simulate_ltv_roi
from .retention import classical_retention, kaplan_meier_curve, survival_retention_points

CHECKPOINTS = (1, 7, 30)
REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA_DIR = REPO_ROOT / "data" / "demo"


@dataclass(slots=True)
class DemoBundle:
    """Container for the synthetic demo dataset."""

    users: pd.DataFrame
    events: pd.DataFrame
    purchases: pd.DataFrame
    flows: pd.DataFrame


def ensure_demo_data(base_dir: Path = DEFAULT_DATA_DIR) -> None:
    """Generate demo data if it is missing."""
    expected = [
        base_dir / "users.csv",
        base_dir / "events.csv",
        base_dir / "purchases.csv",
        base_dir / "economy_flows.csv",
    ]
    if all(path.exists() for path in expected):
        return

    from data.generate_demo_data import main as generate_demo_data

    generate_demo_data(output_dir=base_dir)


def load_demo_data(base_dir: Path = DEFAULT_DATA_DIR) -> DemoBundle:
    """Load the demo dataset from CSV files."""
    ensure_demo_data(base_dir)
    users = pd.read_csv(base_dir / "users.csv", parse_dates=["install_date"])
    events = pd.read_csv(base_dir / "events.csv", parse_dates=["ts"])
    purchases = pd.read_csv(base_dir / "purchases.csv", parse_dates=["ts"])
    flows = pd.read_csv(base_dir / "economy_flows.csv", parse_dates=["ts"])
    return DemoBundle(users=users, events=events, purchases=purchases, flows=flows)


def available_filters(bundle: DemoBundle) -> dict[str, list[str | int]]:
    """Return the supported filter values for UI controls."""
    cohorts = sorted(bundle.users["install_date"].dt.to_period("M").astype(str).unique().tolist())
    segments = sorted(bundle.users["segment"].unique().tolist())
    resource_types = sorted(bundle.flows["resource_type"].unique().tolist())
    return {
        "segments": ["all", *segments],
        "cohorts": ["all", *cohorts],
        "lookback_days": [30, 60, 90, 120],
        "resource_types": ["all", *resource_types],
    }


def observation_end(bundle: DemoBundle) -> pd.Timestamp:
    """Return the last observed timestamp across all fact tables."""
    candidates = [
        bundle.events["ts"].max() if not bundle.events.empty else pd.NaT,
        bundle.purchases["ts"].max() if not bundle.purchases.empty else pd.NaT,
        bundle.flows["ts"].max() if not bundle.flows.empty else pd.NaT,
        bundle.users["install_date"].max() if not bundle.users.empty else pd.NaT,
    ]
    valid = [value for value in candidates if not pd.isna(value)]
    return max(valid) if valid else pd.Timestamp.utcnow()


def filter_users(
    users: pd.DataFrame,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
    observed_until: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Filter the user table by segment, cohort, and recency."""
    frame = users.copy()
    if segment != "all":
        frame = frame[frame["segment"] == segment]
    if cohort != "all":
        frame = frame[frame["install_date"].dt.to_period("M").astype(str) == cohort]
    if lookback_days:
        observed_until = observed_until or frame["install_date"].max()
        threshold = observed_until.normalize() - pd.Timedelta(days=int(lookback_days))
        frame = frame[frame["install_date"] >= threshold]
    return frame


def build_user_metrics(bundle: DemoBundle) -> pd.DataFrame:
    """Assemble a user-level fact table used across all products."""
    users = bundle.users.copy()
    events = bundle.events.copy()
    purchases = bundle.purchases.copy()

    assignments = (
        events[events["event_name"].str.startswith("exp_assignment_")]
        .assign(variant=lambda df: df["event_name"].str.replace("exp_assignment_", "", regex=False))
        .groupby("user_id", as_index=False)["variant"]
        .first()
    )
    conversions = (
        events[events["event_name"] == "conversion_event"]
        .groupby("user_id", as_index=False)
        .size()
        .rename(columns={"size": "converted"})
    )
    conversions["converted"] = conversions["converted"].clip(upper=1)

    sessions = (
        events[events["event_name"] == "session_start"]
        .merge(users[["user_id", "install_date"]], on="user_id", how="left")
        .assign(session_day=lambda df: (df["ts"].dt.normalize() - df["install_date"]).dt.days)
    )
    session_lists = sessions.groupby("user_id", as_index=False)["session_day"].agg(
        lambda values: sorted(pd.Series(values).dropna().astype(int).unique().tolist())
    )
    session_lists.rename(columns={"session_day": "session_days"}, inplace=True)
    session_max = sessions.groupby("user_id", as_index=False)["session_day"].max()
    session_max.rename(columns={"session_day": "last_session_day"}, inplace=True)

    spend = purchases.groupby("user_id", as_index=False)["revenue"].sum()
    spend.rename(columns={"revenue": "total_revenue"}, inplace=True)

    observed_until = observation_end(bundle).normalize()
    metrics = (
        users.merge(assignments, on="user_id", how="left")
        .merge(conversions, on="user_id", how="left")
        .merge(session_lists, on="user_id", how="left")
        .merge(session_max, on="user_id", how="left")
        .merge(spend, on="user_id", how="left")
    )

    metrics["variant"] = metrics["variant"].fillna("A")
    metrics["converted"] = metrics["converted"].fillna(0).astype(int)
    metrics["session_days"] = metrics["session_days"].apply(
        lambda value: value if isinstance(value, list) else [0]
    )
    metrics["last_session_day"] = metrics["last_session_day"].fillna(0).astype(int)
    metrics["total_revenue"] = metrics["total_revenue"].fillna(0.0)
    metrics["cohort"] = metrics["install_date"].dt.to_period("M").astype(str)
    metrics["observed_window"] = (
        observed_until - metrics["install_date"].dt.normalize()
    ).dt.days.clip(lower=1)
    metrics["censored"] = metrics["last_session_day"] >= metrics["observed_window"]
    metrics["duration"] = metrics[["last_session_day", "observed_window"]].min(axis=1) + 1
    metrics["event_observed"] = (~metrics["censored"]).astype(int)
    return metrics


def filtered_metrics(
    bundle: DemoBundle,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
) -> pd.DataFrame:
    """Return filtered user metrics for the selected controls."""
    metrics = build_user_metrics(bundle)
    selected_users = filter_users(
        metrics,
        segment=segment,
        cohort=cohort,
        lookback_days=lookback_days,
        observed_until=observation_end(bundle),
    )
    return selected_users


def filtered_sessions(
    bundle: DemoBundle,
    user_ids: list[int],
) -> pd.DataFrame:
    """Return session records for the selected users."""
    if not user_ids:
        return pd.DataFrame(columns=["user_id", "ts", "event_name", "value", "session_day"])
    users = bundle.users[["user_id", "install_date"]]
    sessions = (
        bundle.events[bundle.events["event_name"] == "session_start"]
        .merge(users, on="user_id", how="left")
        .assign(session_day=lambda df: (df["ts"].dt.normalize() - df["install_date"]).dt.days)
    )
    return sessions[sessions["user_id"].isin(user_ids)]


def filtered_flows(
    bundle: DemoBundle,
    user_ids: list[int],
    lookback_days: int | None = None,
) -> pd.DataFrame:
    """Return flow records for the selected users."""
    frame = bundle.flows.copy()
    if not user_ids:
        return frame.iloc[0:0].copy()
    if "user_id" in frame.columns and user_ids:
        frame = frame[frame["user_id"].isin(user_ids)]
    if lookback_days:
        threshold = observation_end(bundle) - pd.Timedelta(days=int(lookback_days))
        frame = frame[frame["ts"] >= threshold]
    return frame


def conversion_report(
    bundle: DemoBundle,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
) -> dict[str, object]:
    """Return frequentist and Bayesian conversion analytics."""
    metrics = filtered_metrics(bundle, segment=segment, cohort=cohort, lookback_days=lookback_days)

    rows: list[dict[str, object]] = []
    for variant, variant_frame in metrics.groupby("variant", sort=True):
        successes = int(variant_frame["converted"].sum())
        total = int(len(variant_frame))
        wilson = wilson_interval(successes, total)
        clopper = clopper_pearson_interval(successes, total)
        rows.append(
            {
                "variant": variant,
                "successes": successes,
                "total": total,
                "rate": point_rate(successes, total),
                "wilson_low": wilson[0],
                "wilson_high": wilson[1],
                "clopper_low": clopper[0],
                "clopper_high": clopper[1],
            }
        )

    result = {"variants": rows, "comparison": {}, "posterior": {}}
    variants_map = {row["variant"]: row for row in rows}
    a_row = variants_map.get("A", {"successes": 0, "total": 0})
    b_row = variants_map.get("B", {"successes": 0, "total": 0})
    result["comparison"] = compare_rates_noise(
        int(a_row["successes"]),
        int(a_row["total"]),
        int(b_row["successes"]),
        int(b_row["total"]),
    )
    result["posterior"] = {
        "A": posterior_grid(
            int(a_row["successes"]),
            int(a_row["total"]),
            alpha_prior=alpha_prior,
            beta_prior=beta_prior,
        ),
        "B": posterior_grid(
            int(b_row["successes"]),
            int(b_row["total"]),
            alpha_prior=alpha_prior,
            beta_prior=beta_prior,
        ),
        "probability_superiority": probability_superiority(
            int(a_row["successes"]),
            int(a_row["total"]),
            int(b_row["successes"]),
            int(b_row["total"]),
            alpha_prior=alpha_prior,
            beta_prior=beta_prior,
        ),
    }
    return result


def retention_report(
    bundle: DemoBundle,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
) -> dict[str, object]:
    """Return survival and classical retention analytics."""
    metrics = filtered_metrics(bundle, segment=segment, cohort=cohort, lookback_days=lookback_days)
    sessions = filtered_sessions(bundle, metrics["user_id"].tolist())
    unique_session_days = (
        sessions[["user_id", "session_day"]].drop_duplicates()["session_day"].tolist()
    )

    km_curve = kaplan_meier_curve(metrics["duration"], metrics["event_observed"])
    survival_points = survival_retention_points(km_curve, CHECKPOINTS)
    classical_points = classical_retention(
        unique_session_days,
        checkpoints=CHECKPOINTS,
        denominator=len(metrics),
    )

    return {
        "km_curve": km_curve.to_dict(orient="records"),
        "survival_points": survival_points,
        "classical_points": classical_points,
        "hazard_curve": km_curve[["timeline", "hazard_proxy"]].to_dict(orient="records"),
    }


def inequality_report(
    bundle: DemoBundle,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
) -> dict[str, object]:
    """Return Lorenz and Gini analytics."""
    metrics = filtered_metrics(bundle, segment=segment, cohort=cohort, lookback_days=lookback_days)
    values = metrics["total_revenue"].tolist()
    return {
        "lorenz_curve": lorenz_curve(values),
        "gini": gini_coefficient(values),
    }


def ltv_report(
    bundle: DemoBundle,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
    cpi: float = 1.25,
    n_simulations: int = 10_000,
    seed: int = 42,
) -> dict[str, object]:
    """Return Monte Carlo LTV and ROI analytics."""
    metrics = filtered_metrics(bundle, segment=segment, cohort=cohort, lookback_days=lookback_days)
    return simulate_ltv_roi(
        metrics["total_revenue"].tolist(),
        cpi=cpi,
        n_simulations=n_simulations,
        seed=seed,
    )


def flow_report(
    bundle: DemoBundle,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
    resource_type: str = "all",
) -> dict[str, object]:
    """Return flow analytics for the Sankey page."""
    metrics = filtered_metrics(bundle, segment=segment, cohort=cohort, lookback_days=lookback_days)
    flows = filtered_flows(bundle, metrics["user_id"].tolist(), lookback_days=lookback_days)
    sankey = prepare_sankey_links(flows, resource_type=resource_type, segment=segment)
    inflow = flows[flows["target"] == "Wallet"]["amount"].sum()
    outflow = flows[flows["source"] == "Wallet"]["amount"].sum()
    top_sources = (
        flows.groupby("source", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .head(5)
        .to_dict(orient="records")
    )
    top_targets = (
        flows.groupby("target", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .head(5)
        .to_dict(orient="records")
    )
    return {
        "sankey": sankey,
        "net_wallet_balance": float(inflow - outflow),
        "top_sources": top_sources,
        "top_targets": top_targets,
    }


def overview_report(
    bundle: DemoBundle,
    segment: str = "all",
    cohort: str = "all",
    lookback_days: int | None = None,
    cpi: float = 1.25,
    seed: int = 42,
) -> dict[str, object]:
    """Return a compact overview across all analytics blocks."""
    conversions = conversion_report(
        bundle, segment=segment, cohort=cohort, lookback_days=lookback_days
    )
    retention = retention_report(
        bundle, segment=segment, cohort=cohort, lookback_days=lookback_days
    )
    inequality = inequality_report(
        bundle, segment=segment, cohort=cohort, lookback_days=lookback_days
    )
    ltv = ltv_report(
        bundle,
        segment=segment,
        cohort=cohort,
        lookback_days=lookback_days,
        cpi=cpi,
        seed=seed,
    )
    flows = flow_report(bundle, segment=segment, cohort=cohort, lookback_days=lookback_days)
    return {
        "conversions": conversions,
        "retention": retention,
        "inequality": inequality,
        "ltv": ltv,
        "flows": flows,
    }
