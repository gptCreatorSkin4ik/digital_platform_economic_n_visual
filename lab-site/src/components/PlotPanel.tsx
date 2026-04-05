import { useMemo, useRef } from "react";
import Plot from "react-plotly.js";
import Plotly from "plotly.js-dist-min";
import type { Config } from "plotly.js";
import type { FigureSpec } from "../lib/plotBuilders";

type PlotPanelProps = {
  title: string;
  description: string;
  figure: FigureSpec;
  exportName: string;
  note?: string;
};

export function PlotPanel({ title, description, figure, exportName, note }: PlotPanelProps) {
  const graphRef = useRef<any>(null);
  const config = useMemo<Partial<Config>>(
    () => ({
      displayModeBar: true,
      responsive: true,
      displaylogo: false,
    }),
    [],
  );

  const exportImage = (format: "png" | "svg") => {
    const graphDiv = graphRef.current;
    if (!graphDiv) return;
    Plotly.downloadImage(graphDiv, {
      format,
      filename: `${exportName}.${format}`,
      width: 1200,
      height: 800,
    });
  };

  return (
    <section className="plot-panel">
      <div className="plot-copy">
        <p className="eyebrow">Interactive lens</p>
        <h2>{title}</h2>
        <p>{description}</p>
        <div className="button-row">
          <button onClick={() => exportImage("png")}>Export PNG</button>
          <button className="ghost" onClick={() => exportImage("svg")}>
            Export SVG
          </button>
        </div>
        {note ? <p className="plot-note">{note}</p> : null}
      </div>
      <div className="plot-frame">
        <Plot
          data={figure.data}
          layout={figure.layout}
          config={config}
          style={{ width: "100%", height: "100%" }}
          onInitialized={(_, graphDiv) => {
            graphRef.current = graphDiv;
          }}
          onUpdate={(_, graphDiv) => {
            graphRef.current = graphDiv;
          }}
        />
      </div>
    </section>
  );
}
