"""Inequality page."""

from __future__ import annotations

import dash
from dash import Input, Output, dcc, html
from game_econ_lab.figures import make_lorenz_figure
from game_econ_lab.io import inequality_report

from dashboard_app.components import metric_card, page_shell
from dashboard_app.state import get_bundle

dash.register_page(__name__, path="/inequality", name="Inequality")


layout = page_shell(
    "Inequality",
    (
        "Lorenz curve и Gini помогают отделить устойчивую монетизацию "
        "от зависимости от малого числа плательщиков."
    ),
    [
        html.Div(id="inequality-cards", className="metric-grid"),
        dcc.Graph(id="inequality-chart"),
    ],
)


@dash.callback(
    Output("inequality-cards", "children"),
    Output("inequality-chart", "figure"),
    Input("segment-filter", "value"),
    Input("cohort-filter", "value"),
    Input("lookback-filter", "value"),
)
def update_inequality(segment: str, cohort: str, lookback: int):
    """Refresh the inequality page."""
    report = inequality_report(get_bundle(), segment=segment, cohort=cohort, lookback_days=lookback)
    cards = [
        metric_card(
            "Gini", f"{report['gini']:.3f}", "0 означает равенство, 1 — предельную концентрацию."
        )
    ]
    return cards, make_lorenz_figure(report)
