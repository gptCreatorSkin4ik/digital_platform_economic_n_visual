"""Reusable Plotly figures for the dashboard, site, and article export."""

from __future__ import annotations

import plotly.graph_objects as go


def apply_lab_theme(fig: go.Figure) -> go.Figure:
    """Apply a consistent visual theme across figures."""
    fig.update_layout(
        font={"family": "Georgia, Times New Roman, serif", "size": 14, "color": "#1E2433"},
        title_font={"family": "Georgia, Times New Roman, serif", "size": 22, "color": "#13203A"},
        paper_bgcolor="#F5F1E8",
        plot_bgcolor="#FCFAF6",
        margin={"l": 56, "r": 28, "t": 72, "b": 56},
        hoverlabel={"font": {"family": "Consolas, monospace"}},
    )
    fig.update_xaxes(gridcolor="rgba(28, 40, 78, 0.08)", zerolinecolor="rgba(28, 40, 78, 0.12)")
    fig.update_yaxes(gridcolor="rgba(28, 40, 78, 0.08)", zerolinecolor="rgba(28, 40, 78, 0.12)")
    return fig


def make_conversion_interval_figure(report: dict[str, object], method: str = "wilson") -> go.Figure:
    """Create the conversion rate figure with frequentist intervals."""
    variants = report["variants"]
    x = [row["variant"] for row in variants]
    y = [row["rate"] for row in variants]
    error_minus = [row["rate"] - row[f"{method}_low"] for row in variants]
    error_plus = [row[f"{method}_high"] - row["rate"] for row in variants]

    fig = go.Figure()
    fig.add_bar(
        x=x,
        y=y,
        text=[f"{value:.1%}" for value in y],
        textposition="outside",
        marker={"color": ["#264653", "#D97757"]},
        error_y={"type": "data", "array": error_plus, "arrayminus": error_minus},
        name=method.title(),
    )
    fig.update_layout(
        title=(
            "Конверсии и интервалы Wilson"
            if method == "wilson"
            else "Конверсии и интервалы Clopper–Pearson"
        ),
        yaxis_title="Доля конверсии",
        xaxis_title="Вариант",
    )
    return apply_lab_theme(fig)


def make_posterior_figure(report: dict[str, object]) -> go.Figure:
    """Create the posterior density chart for variants A and B."""
    posterior = report["posterior"]
    fig = go.Figure()
    for variant, color in (("A", "#264653"), ("B", "#D97757")):
        curve = posterior[variant]
        fig.add_trace(
            go.Scatter(
                x=curve["theta"],
                y=curve["density"],
                mode="lines",
                name=f"{variant}: mean={curve['mean']:.3f}",
                line={"width": 3, "color": color},
            )
        )

    superiority = posterior["probability_superiority"]
    fig.update_layout(
        title=f"Beta-постериоры A/B, P(θB > θA) = {superiority:.1%}",
        xaxis_title="θ",
        yaxis_title="Плотность",
    )
    return apply_lab_theme(fig)


def make_retention_figure(report: dict[str, object]) -> go.Figure:
    """Create the Kaplan-Meier retention figure."""
    km_curve = report["km_curve"]
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=[row["timeline"] for row in km_curve],
            y=[row["survival"] for row in km_curve],
            mode="lines+markers",
            name="Kaplan–Meier survival",
            line={"color": "#264653", "width": 3},
        )
    )
    figure.add_trace(
        go.Scatter(
            x=list(report["classical_points"].keys()),
            y=list(report["classical_points"].values()),
            mode="markers+text",
            name="Классический retention",
            marker={"size": 12, "color": "#D97757"},
            text=[f"D{day}" for day in report["classical_points"].keys()],
            textposition="top center",
        )
    )
    figure.update_layout(
        title="Kaplan–Meier vs классический retention",
        xaxis_title="Дни с момента установки",
        yaxis_title="Вероятность удержания",
    )
    return apply_lab_theme(figure)


def make_hazard_figure(report: dict[str, object]) -> go.Figure:
    """Create the hazard proxy figure."""
    hazard = report["hazard_curve"]
    figure = go.Figure(
        data=[
            go.Bar(
                x=[row["timeline"] for row in hazard],
                y=[row["hazard_proxy"] for row in hazard],
                marker={"color": "#8AA7A0"},
                name="Hazard proxy",
            )
        ]
    )
    figure.update_layout(
        title="Hazard-proxy по дням churn-событий",
        xaxis_title="День",
        yaxis_title="Доля churn внутри группы риска",
    )
    return apply_lab_theme(figure)


def make_lorenz_figure(report: dict[str, object]) -> go.Figure:
    """Create the Lorenz curve figure."""
    curve = report["lorenz_curve"]
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=curve["population_share"],
            y=curve["income_share"],
            mode="lines",
            name=f"Lorenz, Gini={report['gini']:.3f}",
            line={"color": "#264653", "width": 3},
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Линия равенства",
            line={"dash": "dash", "color": "#D97757"},
        )
    )
    figure.update_layout(
        title="Lorenz curve по тратам игроков",
        xaxis_title="Накопленная доля игроков",
        yaxis_title="Накопленная доля выручки",
    )
    return apply_lab_theme(figure)


def make_ltv_histogram(report: dict[str, object]) -> go.Figure:
    """Create the LTV Monte Carlo histogram."""
    figure = go.Figure()
    figure.add_trace(
        go.Histogram(
            x=report["ltv_samples"],
            nbinsx=40,
            marker={"color": "#264653"},
            opacity=0.85,
            name="LTV samples",
        )
    )
    figure.add_vline(
        x=report["cpi"],
        line_color="#D97757",
        line_width=3,
        annotation_text="CPI",
        annotation_position="top left",
    )
    figure.update_layout(
        title=f"LTV Monte Carlo: P(LTV > CPI) = {report['probability_ltv_gt_cpi']:.1%}",
        xaxis_title="LTV",
        yaxis_title="Количество симуляций",
        bargap=0.05,
    )
    return apply_lab_theme(figure)


def make_sankey_figure(report: dict[str, object]) -> go.Figure:
    """Create the economy Sankey figure."""
    sankey = report["sankey"]
    figure = go.Figure(
        data=[
            go.Sankey(
                node={
                    "label": sankey["nodes"],
                    "pad": 16,
                    "thickness": 18,
                    "color": [
                        "#264653" if node == "Wallet" else "#8AA7A0" for node in sankey["nodes"]
                    ],
                },
                link={
                    "source": sankey["source"],
                    "target": sankey["target"],
                    "value": sankey["value"],
                    "label": sankey["label"],
                    "color": "rgba(217, 119, 87, 0.45)",
                },
            )
        ]
    )
    figure.update_layout(title="Taps / sinks: потоки ресурсов через Wallet")
    return apply_lab_theme(figure)
