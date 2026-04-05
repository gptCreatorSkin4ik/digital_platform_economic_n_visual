"""Retention page."""

from __future__ import annotations

import dash
from dash import Input, Output, dcc
from game_econ_lab.figures import make_hazard_figure, make_retention_figure
from game_econ_lab.io import retention_report

from dashboard_app.components import page_shell
from dashboard_app.state import get_bundle

dash.register_page(__name__, path="/retention", name="Retention")


layout = page_shell(
    "Retention",
    (
        "Kaplan–Meier учитывает цензурирование, поэтому значения D1/D7/D30 "
        "здесь отличаются от грубого exact-day retention."
    ),
    [
        dcc.Graph(id="retention-km"),
        dcc.Graph(id="retention-hazard"),
    ],
)


@dash.callback(
    Output("retention-km", "figure"),
    Output("retention-hazard", "figure"),
    Input("segment-filter", "value"),
    Input("cohort-filter", "value"),
    Input("lookback-filter", "value"),
)
def update_retention(segment: str, cohort: str, lookback: int):
    """Refresh retention page."""
    report = retention_report(get_bundle(), segment=segment, cohort=cohort, lookback_days=lookback)
    return make_retention_figure(report), make_hazard_figure(report)
