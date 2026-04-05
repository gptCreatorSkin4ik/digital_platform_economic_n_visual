import { useMemo } from "react";
import { PlotPanel } from "../components/PlotPanel";
import { useLabContext } from "../context";
import { sankeyFigure } from "../lib/plotBuilders";
import { useJsonPayload } from "../lib/useJsonPayload";
import { PageScaffold } from "./PageScaffold";

export function FlowsPage() {
  const { segment } = useLabContext();
  const { data } = useJsonPayload<any>("generated/flows.json");
  const report = data?.[segment] ?? data?.all;
  const figure = useMemo(() => (report ? sankeyFigure(report) : null), [report]);

  if (!report || !figure) return <p>Загружаем flows-слой…</p>;

  return (
    <PageScaffold
      title="Flows"
      summary="Taps и sinks лучше считываются как потоковая система: в этом режиме сразу видно, где экономика накачивается, а где выравнивается."
      aside="Sankey здесь построен по воспроизводимому synthetic dataset и помогает разговаривать о balance не в абстракции, а в конкретных узлах."
    >
      <PlotPanel
        title="Economy Sankey"
        description="Wallet выступает центральным буфером между источниками ресурсов и поглощающими механиками."
        figure={figure}
        exportName={`sankey-${segment}`}
        note={`Net Wallet Balance = ${report.net_wallet_balance.toFixed(0)}`}
      />
      <section className="text-columns">
        <div>
          <h3>Top taps</h3>
          <ul>
            {report.top_sources.map((row: any) => (
              <li key={row.source}>
                {row.source}: {row.amount.toFixed(0)}
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h3>Top sinks</h3>
          <ul>
            {report.top_targets.map((row: any) => (
              <li key={row.target}>
                {row.target}: {row.amount.toFixed(0)}
              </li>
            ))}
          </ul>
        </div>
      </section>
    </PageScaffold>
  );
}

