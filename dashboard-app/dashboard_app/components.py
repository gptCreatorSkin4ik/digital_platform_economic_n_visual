"""Reusable UI components for the Dash dashboard."""

from __future__ import annotations

from dash import dcc, html, page_registry

from .state import FILTERS


def nav_links() -> list[html.A]:
    """Render navigation links from the Dash page registry."""
    ordered_paths = [
        "/",
        "/conversions",
        "/retention",
        "/ltv-roi",
        "/inequality",
        "/flows",
    ]
    pages = sorted(
        page_registry.values(),
        key=lambda page: ordered_paths.index(page["path"]) if page["path"] in ordered_paths else 99,
    )
    return [dcc.Link(page["name"], href=page["path"], className="nav-link") for page in pages]


def control_panel() -> html.Div:
    """Render the shared sidebar control panel."""
    return html.Div(
        className="control-panel",
        children=[
            html.Div(
                className="brand-block",
                children=[
                    html.P("Dashboard Prototype", className="eyebrow"),
                    html.H1("Лаборатория экономики игр"),
                    html.P(
                        (
                            "Единый аналитический слой для частотных, байесовских "
                            "и экономических сигналов."
                        ),
                        className="lede",
                    ),
                ],
            ),
            html.Div(className="nav-stack", children=nav_links()),
            html.Div(
                className="control-stack",
                children=[
                    html.Label("Сегмент"),
                    dcc.Dropdown(
                        id="segment-filter",
                        options=[
                            {"label": value.title(), "value": value}
                            for value in FILTERS["segments"]
                        ],
                        value="all",
                        clearable=False,
                    ),
                    html.Label("Когорта установки"),
                    dcc.Dropdown(
                        id="cohort-filter",
                        options=[{"label": value, "value": value} for value in FILTERS["cohorts"]],
                        value="all",
                        clearable=False,
                    ),
                    html.Label("Период, дней"),
                    dcc.Dropdown(
                        id="lookback-filter",
                        options=[
                            {"label": f"Последние {value} дней", "value": value}
                            for value in FILTERS["lookback_days"]
                        ],
                        value=120,
                        clearable=False,
                    ),
                    html.Label("Frequentist method"),
                    dcc.Dropdown(
                        id="method-filter",
                        options=[
                            {"label": "Wilson", "value": "wilson"},
                            {"label": "Clopper–Pearson", "value": "clopper"},
                        ],
                        value="wilson",
                        clearable=False,
                    ),
                    html.Label("Prior α (априорные успехи)"),
                    dcc.Input(id="prior-alpha", type="number", value=1.0, min=0.1, step=0.1),
                    html.Label("Prior β (априорные неуспехи)"),
                    dcc.Input(id="prior-beta", type="number", value=1.0, min=0.1, step=0.1),
                    html.Label("Monte Carlo N (число симуляций)"),
                    dcc.Input(id="mc-sims", type="number", value=5000, min=1000, step=500),
                    html.Label("Seed симуляции"),
                    dcc.Input(id="mc-seed", type="number", value=42, min=1, step=1),
                    html.Label("CPI (cost per install)"),
                    dcc.Input(id="cpi-input", type="number", value=1.25, min=0.1, step=0.05),
                    html.Label("Resource type"),
                    dcc.Dropdown(
                        id="resource-filter",
                        options=[
                            {"label": value.title(), "value": value}
                            for value in FILTERS["resource_types"]
                        ],
                        value="all",
                        clearable=False,
                    ),
                ],
            ),
            html.Div(
                className="note-block",
                children=(
                    "Prior α/β задают стартовую уверенность в Bayesian-оценке конверсии: "
                    "чем больше значения, тем сильнее влияние априорного ожидания. "
                    "Seed меняет конкретную случайную выборку Monte Carlo, а CPI сдвигает "
                    "границу окупаемости и влияет на P(LTV > CPI)."
                ),
            ),
        ],
    )


def metric_card(title: str, value: str, helper: str) -> html.Div:
    """Render a metric card."""
    return html.Div(
        className="metric-card",
        children=[
            html.P(title, className="metric-title"),
            html.H2(value, className="metric-value"),
            html.P(helper, className="metric-helper"),
        ],
    )


def page_shell(title: str, subtitle: str, body: list) -> html.Div:
    """Wrap page content with a consistent heading."""
    return html.Div(
        className="page-shell",
        children=[
            html.Div(
                className="page-header",
                children=[
                    html.P("Explorable view", className="eyebrow"),
                    html.H2(title),
                    html.P(subtitle),
                ],
            ),
            *body,
        ],
    )
