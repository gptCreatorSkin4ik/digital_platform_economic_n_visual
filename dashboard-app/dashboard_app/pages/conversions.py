"""Conversions page."""

from __future__ import annotations

import dash
from dash import Input, Output, dcc, html
from game_econ_lab.figures import make_conversion_interval_figure, make_posterior_figure
from game_econ_lab.io import conversion_report

from dashboard_app.components import page_shell
from dashboard_app.state import get_bundle

dash.register_page(__name__, path="/conversions", name="Conversions")


layout = page_shell(
    "Conversions",
    "Частотные интервалы и Bayesian layer показывают не только lift, но и ширину шума вокруг него.",
    [
        html.Div(id="conversion-summary", className="callout"),
        html.Div(
            className="chart-grid",
            children=[dcc.Graph(id="conversion-intervals"), dcc.Graph(id="conversion-posterior")],
        ),
    ],
)


@dash.callback(
    Output("conversion-summary", "children"),
    Output("conversion-intervals", "figure"),
    Output("conversion-posterior", "figure"),
    Input("segment-filter", "value"),
    Input("cohort-filter", "value"),
    Input("lookback-filter", "value"),
    Input("method-filter", "value"),
    Input("prior-alpha", "value"),
    Input("prior-beta", "value"),
)
def update_conversions(
    segment: str,
    cohort: str,
    lookback: int,
    method: str,
    alpha_prior: float,
    beta_prior: float,
):
    """Refresh conversion page."""
    report = conversion_report(
        get_bundle(),
        segment=segment,
        cohort=cohort,
        lookback_days=lookback,
        alpha_prior=alpha_prior,
        beta_prior=beta_prior,
    )
    comparison = report["comparison"]
    posterior = report["posterior"]
    summary = html.Div(
        className="summary-stack",
        children=[
            html.P(
                f"Разница B-A = {comparison['difference']:.2%}; "
                f"шум (SE) = {comparison['noise']:.2%}; "
                f"P(θB > θA) = {posterior['probability_superiority']:.1%}."
            ),
            html.P(
                f"Prior = Beta({alpha_prior:.2f}, {beta_prior:.2f}), "
                f"effective sample size = {alpha_prior + beta_prior:.2f}."
            ),
            html.P(
                f"Posterior A: 95% CrI [{posterior['A']['ci_low']:.2%}, "
                f"{posterior['A']['ci_high']:.2%}]"
            ),
            html.P(
                f"Posterior B: 95% CrI [{posterior['B']['ci_low']:.2%}, "
                f"{posterior['B']['ci_high']:.2%}]"
            ),
            html.Ul(
                children=[
                    html.Li("Prior α и β задают начальную уверенность до данных эксперимента."),
                    html.Li("SE — стандартная ошибка: насколько шумной может быть оценка lift."),
                    html.Li("CrI — байесовский интервал правдоподобных значений конверсии."),
                ]
            ),
        ],
    )
    return (
        summary,
        make_conversion_interval_figure(
            report, method="clopper" if method == "clopper" else "wilson"
        ),
        make_posterior_figure(report, alpha_prior=alpha_prior, beta_prior=beta_prior),
    )
