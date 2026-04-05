"""Flows page."""

from __future__ import annotations

import dash
from dash import Input, Output, dcc, html
from game_econ_lab.figures import make_sankey_figure
from game_econ_lab.io import flow_report

from dashboard_app.components import metric_card, page_shell
from dashboard_app.state import get_bundle

dash.register_page(__name__, path="/flows", name="Flows")


layout = page_shell(
    "Flows",
    (
        "Sankey-диаграмма показывает taps/sinks как управляемую экономическую систему, "
        "а не просто сумму выданных ресурсов."
    ),
    [
        html.Div(id="flow-cards", className="metric-grid"),
        dcc.Graph(id="flow-chart"),
        html.Div(id="flow-toplists", className="toplist-grid"),
    ],
)


@dash.callback(
    Output("flow-cards", "children"),
    Output("flow-chart", "figure"),
    Output("flow-toplists", "children"),
    Input("segment-filter", "value"),
    Input("cohort-filter", "value"),
    Input("lookback-filter", "value"),
    Input("resource-filter", "value"),
)
def update_flows(segment: str, cohort: str, lookback: int, resource_type: str):
    """Refresh the flows page."""
    report = flow_report(
        get_bundle(),
        segment=segment,
        cohort=cohort,
        lookback_days=lookback,
        resource_type=resource_type,
    )
    cards = [
        metric_card(
            "Net Wallet Balance",
            f"{report['net_wallet_balance']:.0f}",
            "Положительное значение значит, что taps сейчас опережают sinks.",
        )
    ]
    toplists = [
        html.Div(
            className="toplist-card",
            children=[
                html.H3("Top sources"),
                html.Ul(
                    [
                        html.Li(f"{row['source']}: {row['amount']:.0f}")
                        for row in report["top_sources"]
                    ]
                ),
            ],
        ),
        html.Div(
            className="toplist-card",
            children=[
                html.H3("Top targets"),
                html.Ul(
                    [
                        html.Li(f"{row['target']}: {row['amount']:.0f}")
                        for row in report["top_targets"]
                    ]
                ),
            ],
        ),
    ]
    return cards, make_sankey_figure(report), toplists
