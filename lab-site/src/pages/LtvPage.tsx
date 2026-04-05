import { useMemo } from "react";
import { PlotPanel } from "../components/PlotPanel";
import { useLabContext } from "../context";
import { ltvFigure } from "../lib/plotBuilders";
import { useJsonPayload } from "../lib/useJsonPayload";
import { PageScaffold } from "./PageScaffold";

export function LtvPage() {
  const { segment } = useLabContext();
  const { data } = useJsonPayload<any>("generated/ltv.json");
  const report = data?.[segment] ?? data?.all;
  const figure = useMemo(() => (report ? ltvFigure(report) : null), [report]);

  if (!report || !figure) return <p>Загружаем LTV-слой…</p>;

  return (
    <PageScaffold
      title="LTV"
      summary="LTV и ROI полезно смотреть как распределение исходов, а не как одно среднее: так лучше видны медиана, хвост и риск недоокупаемости."
      aside="Monte Carlo здесь показывает эмпирически правдоподобные траектории user-level LTV, а не обещает одну «истинную» цифру."
    >
      <PlotPanel
        title="Monte Carlo LTV / ROI"
        description="Гистограмма показывает спектр возможных исходов и отдельно подчёркивает, где проходит линия CPI."
        figure={figure}
        exportName={`ltv-${segment}`}
        note={`P10=${report.p10.toFixed(2)} · Median=${report.p50.toFixed(2)} · P90=${report.p90.toFixed(2)}`}
      />
    </PageScaffold>
  );
}

