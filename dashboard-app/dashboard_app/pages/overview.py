"""Overview page."""

from __future__ import annotations

import dash
from dash import Input, Output, dcc, html
from game_econ_lab.figures import (
    make_conversion_interval_figure,
    make_ltv_histogram,
    make_retention_figure,
)
from game_econ_lab.io import overview_report

from dashboard_app.components import metric_card, page_shell
from dashboard_app.state import get_bundle

dash.register_page(__name__, path="/", name="Overview")


layout = page_shell(
    "Overview",
    "Быстрый срез по конверсиям, удержанию, монетизации и ресурсному балансу на одной панели.",
    [
        html.Div(id="overview-cards", className="metric-grid"),
        html.Div(
            className="chart-grid",
            children=[
                dcc.Graph(id="overview-conversions"),
                dcc.Graph(id="overview-retention"),
                dcc.Graph(id="overview-ltv"),
            ],
        ),
    ],
)


@dash.callback(
    Output("overview-cards", "children"),
    Output("overview-conversions", "figure"),
    Output("overview-retention", "figure"),
    Output("overview-ltv", "figure"),
    Input("segment-filter", "value"),
    Input("cohort-filter", "value"),
    Input("lookback-filter", "value"),
    Input("cpi-input", "value"),
    Input("mc-seed", "value"),
)
def update_overview(segment: str, cohort: str, lookback: int, cpi: float, seed: int):
    """Refresh the overview page."""
    report = overview_report(
        get_bundle(), segment=segment, cohort=cohort, lookback_days=lookback, cpi=cpi, seed=seed
    )
    conversion_rows = {row["variant"]: row for row in report["conversions"]["variants"]}
    cards = [
        metric_card("CR A", f"{conversion_rows['A']['rate']:.1%}", "Точечная оценка конверсии A."),
        metric_card("CR B", f"{conversion_rows['B']['rate']:.1%}", "Точечная оценка конверсии B."),
        metric_card(
            "D1 / D7 / D30",
            " / ".join(f"{value:.1%}" for value in report["retention"]["survival_points"].values()),
            "Значения из Kaplan–Meier survival.",
        ),
        metric_card(
            "Median / P90 LTV",
            f"{report['ltv']['p50']:.2f} / {report['ltv']['p90']:.2f}",
            "Квантили Monte Carlo по LTV.",
        ),
        metric_card(
            "Gini", f"{report['inequality']['gini']:.3f}", "Концентрация выручки по игрокам."
        ),
        metric_card(
            "Net Wallet",
            f"{report['flows']['net_wallet_balance']:.0f}",
            "Превышение taps над sinks для Wallet.",
        ),
    ]
    return (
        cards,
        make_conversion_interval_figure(report["conversions"], method="wilson"),
        make_retention_figure(report["retention"]),
        make_ltv_histogram(report["ltv"]),
    )
