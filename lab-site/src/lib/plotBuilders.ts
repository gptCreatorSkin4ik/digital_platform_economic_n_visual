import type { Layout } from "plotly.js";

export type FigureSpec = {
  data: Array<Record<string, unknown>>;
  layout: Record<string, unknown>;
};

const baseLayout: Partial<Layout> = {
  paper_bgcolor: "#f5f1e8",
  plot_bgcolor: "#fcfaf6",
  font: { family: "Georgia, serif", color: "#14213d", size: 14 },
  margin: { l: 56, r: 20, t: 72, b: 56 },
};

export function conversionFigure(report: any, method: "wilson" | "clopper") {
  const keyPrefix = method === "clopper" ? "clopper" : "wilson";
  const data = [
    {
      type: "bar",
      x: report.variants.map((row: any) => row.variant),
      y: report.variants.map((row: any) => row.rate),
      marker: { color: ["#264653", "#d97757"] },
      text: report.variants.map((row: any) => `${(row.rate * 100).toFixed(1)}%`),
      textposition: "outside",
      error_y: {
        type: "data",
        array: report.variants.map((row: any) => row[`${keyPrefix}_high`] - row.rate),
        arrayminus: report.variants.map((row: any) => row.rate - row[`${keyPrefix}_low`]),
      },
    },
  ];
  const layout: Partial<Layout> = {
    ...baseLayout,
    title: method === "wilson" ? "Wilson intervals" : "Clopper–Pearson intervals",
    xaxis: { title: "Вариант" },
    yaxis: { title: "Доля конверсии", tickformat: ".0%" },
  };
  return { data, layout };
}

export function posteriorFigure(report: any) {
  const data = ["A", "B"].map((variant, index) => ({
    type: "scatter",
    mode: "lines",
    x: report.posterior[variant].theta,
    y: report.posterior[variant].density,
    name: `${variant}: mean ${(report.posterior[variant].mean * 100).toFixed(1)}%`,
    line: { color: index === 0 ? "#264653" : "#d97757", width: 3 },
  }));
  const layout: Partial<Layout> = {
    ...baseLayout,
    title: `Beta posteriors, P(θB > θA) = ${(report.posterior.probability_superiority * 100).toFixed(1)}%`,
    xaxis: { title: "θ" },
    yaxis: { title: "Плотность" },
  };
  return { data, layout };
}

export function retentionFigure(report: any) {
  const data = [
    {
      type: "scatter",
      mode: "lines+markers",
      x: report.km_curve.map((row: any) => row.timeline),
      y: report.km_curve.map((row: any) => row.survival),
      name: "Kaplan–Meier survival",
      line: { color: "#264653", width: 3 },
    },
    {
      type: "scatter",
      mode: "markers+text",
      x: Object.keys(report.classical_points).map(Number),
      y: Object.values(report.classical_points),
      name: "Классический retention",
      marker: { color: "#d97757", size: 11 },
      text: Object.keys(report.classical_points).map((day) => `D${day}`),
      textposition: "top center",
    },
  ];
  const layout: Partial<Layout> = {
    ...baseLayout,
    title: "Kaplan–Meier и classical retention",
    xaxis: { title: "Дни" },
    yaxis: { title: "Вероятность удержания", tickformat: ".0%" },
  };
  return { data, layout };
}

export function hazardFigure(report: any) {
  return {
    data: [
      {
        type: "bar",
        x: report.hazard_curve.map((row: any) => row.timeline),
        y: report.hazard_curve.map((row: any) => row.hazard_proxy),
        marker: { color: "#8aa7a0" },
        name: "Hazard proxy",
      },
    ],
    layout: {
      ...baseLayout,
      title: "Hazard proxy",
      xaxis: { title: "День churn-события" },
      yaxis: { title: "Доля churn внутри risk set", tickformat: ".0%" },
    },
  };
}

export function ltvFigure(report: any) {
  return {
    data: [
      {
        type: "histogram",
        x: report.ltv_samples,
        nbinsx: 36,
        marker: { color: "#264653" },
        name: "LTV samples",
      },
    ],
    layout: {
      ...baseLayout,
      title: `Monte Carlo LTV, P(LTV > CPI) = ${(report.probability_ltv_gt_cpi * 100).toFixed(1)}%`,
      xaxis: { title: "LTV" },
      yaxis: { title: "Частота" },
      shapes: [
        {
          type: "line",
          x0: report.cpi,
          x1: report.cpi,
          y0: 0,
          y1: 1,
          yref: "paper",
          line: { color: "#d97757", width: 3 },
        },
      ],
      annotations: [{ x: report.cpi, y: 1, yref: "paper", text: "CPI", showarrow: false }],
    },
  };
}

export function lorenzFigure(report: any) {
  return {
    data: [
      {
        type: "scatter",
        mode: "lines",
        x: report.lorenz_curve.population_share,
        y: report.lorenz_curve.income_share,
        name: `Lorenz, Gini=${report.gini.toFixed(3)}`,
        line: { color: "#264653", width: 3 },
      },
      {
        type: "scatter",
        mode: "lines",
        x: [0, 1],
        y: [0, 1],
        name: "Линия равенства",
        line: { color: "#d97757", dash: "dash" },
      },
    ],
    layout: {
      ...baseLayout,
      title: "Lorenz curve по выручке",
      xaxis: { title: "Доля игроков", tickformat: ".0%" },
      yaxis: { title: "Доля выручки", tickformat: ".0%" },
    },
  };
}

export function sankeyFigure(report: any) {
  return {
    data: [
      {
        type: "sankey",
        node: {
          label: report.sankey.nodes,
          pad: 16,
          thickness: 18,
          color: report.sankey.nodes.map((node: string) => (node === "Wallet" ? "#264653" : "#8aa7a0")),
        },
        link: {
          source: report.sankey.source,
          target: report.sankey.target,
          value: report.sankey.value,
          color: "rgba(217, 119, 87, 0.45)",
        },
      },
    ],
    layout: {
      ...baseLayout,
      title: "Taps / sinks через Wallet",
    },
  };
}
