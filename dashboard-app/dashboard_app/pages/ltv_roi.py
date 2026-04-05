"""LTV and ROI page."""

from __future__ import annotations

import dash
from dash import Input, Output, dcc, html
from game_econ_lab.figures import (
    make_ltv_forecast_figure,
    make_ltv_histogram,
    make_ltv_sensitivity_figure,
)
from game_econ_lab.io import ltv_report

from dashboard_app.components import metric_card, page_shell
from dashboard_app.state import get_bundle

dash.register_page(__name__, path="/ltv-roi", name="LTV/ROI")


layout = page_shell(
    "LTV / ROI",
    (
        "Monte Carlo показывает распределение исходов, чтобы медиана, хвост "
        "и вероятность окупаемости считывались отдельно."
    ),
    [
        html.Div(id="ltv-summary", className="callout"),
        html.Div(id="ltv-cards", className="metric-grid"),
        html.Div(
            className="chart-grid",
            children=[
                dcc.Graph(id="ltv-chart"),
                dcc.Graph(id="ltv-forecast-chart"),
                dcc.Graph(id="ltv-sensitivity-chart"),
            ],
        ),
    ],
)


@dash.callback(
    Output("ltv-summary", "children"),
    Output("ltv-cards", "children"),
    Output("ltv-chart", "figure"),
    Output("ltv-forecast-chart", "figure"),
    Output("ltv-sensitivity-chart", "figure"),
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
        get_bundle(),
        segment=segment,
        cohort=cohort,
        lookback_days=lookback,
        cpi=cpi,
        n_simulations=n_simulations,
        seed=seed,
    )
    forecast = report["forecast_curve"]
    timeline = forecast["timeline"]
    try:
        idx_d30 = timeline.index(30)
    except ValueError:
        idx_d30 = min(range(len(timeline)), key=lambda i: abs(timeline[i] - 30))
    payback_d30 = forecast["payback_probability"][idx_d30]

    summary = html.Div(
        className="summary-stack",
        children=[
            html.P("ROI = (LTV - CPI) / CPI"),
            html.P(f"Текущий CPI = {report['cpi']:.2f}; текущий seed = {report['seed']}"),
            html.P(
                "Seed меняет конкретный Monte Carlo draw, поэтому форма распределения "
                "может слегка двигаться между запусками."
            ),
            html.P(
                "Dataset не должен кэшироваться после генерации новых CSV: "
                "дашборд автоматически перечитывает bundle при изменении файлов demo-data."
            ),
            html.P(report["recommendation"]["rationale"]),
        ],
    )

    cards = [
        metric_card("P10", f"{report['p10']:.2f}", "Нижняя граница правдоподобного исхода."),
        metric_card("Median", f"{report['p50']:.2f}", "Медианный LTV по симуляциям."),
        metric_card("P90", f"{report['p90']:.2f}", "Правый хвост для сильных cohort outcomes."),
        metric_card(
            "P(LTV > CPI)", f"{report['probability_ltv_gt_cpi']:.1%}", "Вероятность окупить CPI."
        ),
        metric_card(
            "Payback by D30", f"{payback_d30:.1%}", "Вероятность выйти в payback к 30 дню."
        ),
        metric_card(
            "Action",
            report["recommendation"]["label"],
            "Рекомендация по масштабу закупки на основе риска и ROI.",
        ),
    ]
    return (
        summary,
        cards,
        make_ltv_histogram(report),
        make_ltv_forecast_figure(report),
        make_ltv_sensitivity_figure(report),
    )
