"""Export reproducible article figures from the shared analytics layer."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(REPO_ROOT / ".mplconfig"))

import matplotlib.pyplot as plt
from matplotlib.sankey import Sankey

from game_econ_lab.io import (
    DEFAULT_DATA_DIR,
    conversion_report,
    filtered_flows,
    filtered_metrics,
    inequality_report,
    load_demo_data,
    ltv_report,
    retention_report,
)


FIGURE_ORDER = [
    "posterior_ab.png",
    "retention_km.png",
    "lorenz_curve.png",
    "ltv_monte_carlo.png",
    "economy_sankey.png",
]

COLORS = {
    "ink": "#264653",
    "accent": "#D97757",
    "muted": "#8AA7A0",
    "paper": "#FCFAF6",
}


def base_figure() -> tuple[plt.Figure, plt.Axes]:
    """Create a consistent figure canvas."""
    figure, axis = plt.subplots(figsize=(12, 7), facecolor=COLORS["paper"])
    axis.set_facecolor(COLORS["paper"])
    return figure, axis


def export_posterior(output_path: Path) -> None:
    """Render the posterior A/B chart."""
    report = conversion_report(load_demo_data(DEFAULT_DATA_DIR), lookback_days=120)
    figure, axis = base_figure()
    axis.plot(
        report["posterior"]["A"]["theta"],
        report["posterior"]["A"]["density"],
        color=COLORS["ink"],
        linewidth=2.6,
        label="A",
    )
    axis.plot(
        report["posterior"]["B"]["theta"],
        report["posterior"]["B"]["density"],
        color=COLORS["accent"],
        linewidth=2.6,
        label="B",
    )
    axis.set_title(
        "Beta-Bernoulli posteriors, "
        f"P(theta_B > theta_A) = {report['posterior']['probability_superiority']:.1%}"
    )
    axis.set_xlabel("theta")
    axis.set_ylabel("Density")
    axis.grid(alpha=0.18)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(output_path, dpi=180)
    plt.close(figure)


def export_retention(output_path: Path) -> None:
    """Render the retention comparison chart."""
    report = retention_report(load_demo_data(DEFAULT_DATA_DIR), lookback_days=120)
    figure, axis = base_figure()
    axis.plot(
        [row["timeline"] for row in report["km_curve"]],
        [row["survival"] for row in report["km_curve"]],
        color=COLORS["ink"],
        linewidth=2.6,
        marker="o",
        label="Kaplan-Meier",
    )
    axis.scatter(
        list(report["classical_points"].keys()),
        list(report["classical_points"].values()),
        color=COLORS["accent"],
        s=90,
        label="Classic retention",
        zorder=3,
    )
    for day, value in report["survival_points"].items():
        axis.annotate(
            f"D{day}: {value:.1%}",
            (day, value),
            textcoords="offset points",
            xytext=(0, 10),
        )
    axis.set_title("Kaplan-Meier survival vs classic retention")
    axis.set_xlabel("Days since install")
    axis.set_ylabel("Retention probability")
    axis.grid(alpha=0.18)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(output_path, dpi=180)
    plt.close(figure)


def export_lorenz(output_path: Path) -> None:
    """Render the Lorenz curve chart."""
    report = inequality_report(load_demo_data(DEFAULT_DATA_DIR), lookback_days=120)
    curve = report["lorenz_curve"]
    figure, axis = base_figure()
    axis.plot(
        curve["population_share"],
        curve["income_share"],
        color=COLORS["ink"],
        linewidth=2.8,
        label=f"Lorenz, Gini={report['gini']:.3f}",
    )
    axis.plot([0, 1], [0, 1], linestyle="--", color=COLORS["accent"], label="Equality line")
    axis.set_title("Lorenz curve for player spending")
    axis.set_xlabel("Cumulative player share")
    axis.set_ylabel("Cumulative revenue share")
    axis.grid(alpha=0.18)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(output_path, dpi=180)
    plt.close(figure)


def export_ltv(output_path: Path) -> None:
    """Render the Monte Carlo LTV histogram."""
    report = ltv_report(load_demo_data(DEFAULT_DATA_DIR), lookback_days=120)
    figure, axis = base_figure()
    axis.hist(report["ltv_samples"], bins=40, color=COLORS["ink"], alpha=0.88)
    axis.axvline(report["cpi"], color=COLORS["accent"], linewidth=2.8, label="CPI")
    axis.set_title(f"Monte Carlo LTV, P(LTV > CPI) = {report['probability_ltv_gt_cpi']:.1%}")
    axis.set_xlabel("LTV")
    axis.set_ylabel("Simulation count")
    axis.grid(alpha=0.18)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(output_path, dpi=180)
    plt.close(figure)


def export_sankey(output_path: Path) -> None:
    """Render a wallet-centered Sankey chart."""
    bundle = load_demo_data(DEFAULT_DATA_DIR)
    metrics = filtered_metrics(bundle, lookback_days=120)
    flows = filtered_flows(bundle, metrics["user_id"].tolist(), lookback_days=120)
    inflows = (
        flows[flows["target"] == "Wallet"]
        .groupby("source", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .head(3)
    )
    outflows = (
        flows[flows["source"] == "Wallet"]
        .groupby("target", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .head(3)
    )

    figure = plt.figure(figsize=(12, 7), facecolor=COLORS["paper"])
    axis = figure.add_subplot(1, 1, 1, xticks=[], yticks=[])
    sankey = Sankey(ax=axis, scale=0.0008, format="%.0f")

    positive = inflows["amount"].tolist()
    negative = [-value for value in outflows["amount"].tolist()]
    balance = sum(positive) + sum(negative)
    flows_vector = positive + negative
    labels_vector = [str(label) for label in inflows["source"]] + [
        str(label) for label in outflows["target"]
    ]
    orientations = [1] * len(positive) + [-1] * len(negative)

    if abs(balance) > 1e-6:
        flows_vector.append(-balance)
        labels_vector.append("Balance")
        orientations.append(0)

    sankey.add(
        flows=flows_vector,
        labels=labels_vector,
        orientations=orientations,
        pathlengths=[0.35] * len(flows_vector),
        facecolor=COLORS["muted"],
        alpha=0.75,
    )
    sankey.finish()
    axis.set_title("Wallet-centered taps and sinks")
    figure.tight_layout()
    figure.savefig(output_path, dpi=180)
    plt.close(figure)


EXPORTERS = {
    "posterior_ab.png": export_posterior,
    "retention_km.png": export_retention,
    "lorenz_curve.png": export_lorenz,
    "ltv_monte_carlo.png": export_ltv,
    "economy_sankey.png": export_sankey,
}


def export_figures(output_dir: Path | None = None) -> None:
    """Write PNG figures for the article."""
    target = output_dir or REPO_ROOT / "article" / "figures"
    target.mkdir(parents=True, exist_ok=True)
    for name in FIGURE_ORDER:
        EXPORTERS[name](target / name)
    print(f"Article figures exported to {target}")


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--figure", type=str, default=None)
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args()
    if args.figure:
        target = args.output_dir or REPO_ROOT / "article" / "figures"
        target.mkdir(parents=True, exist_ok=True)
        EXPORTERS[args.figure](target / args.figure)
    else:
        export_figures(output_dir=args.output_dir)


if __name__ == "__main__":
    main()
