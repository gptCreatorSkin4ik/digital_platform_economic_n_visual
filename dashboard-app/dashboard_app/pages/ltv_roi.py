"""LTV and ROI page."""

from __future__ import annotations

import dash
from dash import Input, Output, dcc, html
from game_econ_lab.figures import make_ltv_histogram
from game_econ_lab.io import ltv_report

from dashboard_app.components import metric_card, page_shell
from dashboard_app.state import BUNDLE

dash.register_page(__name__, path="/ltv-roi", name="LTV/ROI")


layout = page_shell(
    "LTV / ROI",
    (
        "Monte Carlo показывает распределение исходов, чтобы медиана, хвост "
        "и вероятность окупаемости считывались отдельно."
    ),
    [
        html.Div(id="ltv-cards", className="metric-grid"),
        dcc.Graph(id="ltv-chart"),
    ],
)


@dash.callback(
    Output("ltv-cards", "children"),
    Output("ltv-chart", "figure"),
    Input("segment-filter", "value"),
    Input("cohort-filter", "value"),
    Input("lookback-filter", "value"),
    Input("cpi-input", "value"),
    Input("mc-sims", "value"),
    Input("mc-seed", "value"),
)
def update_ltv(segment: str, cohort: str, lookback: int, cpi: float, n_simulations: int, seed: int):
    """Refresh the LTV/ROI page."""
    report = ltv_report(
        BUNDLE,
        segment=segment,
        cohort=cohort,
        lookback_days=lookback,
        cpi=cpi,
        n_simulations=n_simulations,
        seed=seed,
    )
    cards = [
        metric_card("P10", f"{report['p10']:.2f}", "Нижняя граница правдоподобного исхода."),
        metric_card("Median", f"{report['p50']:.2f}", "Медианный LTV по симуляциям."),
        metric_card("P90", f"{report['p90']:.2f}", "Правый хвост для сильных cohort outcomes."),
        metric_card(
            "P(LTV > CPI)", f"{report['probability_ltv_gt_cpi']:.1%}", "Вероятность окупить CPI."
        ),
    ]
    return cards, make_ltv_histogram(report)
