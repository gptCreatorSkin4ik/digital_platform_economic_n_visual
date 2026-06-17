import { useMemo } from "react";
import { PlotPanel } from "../components/PlotPanel";
import { useLabContext } from "../context";
import { lorenzFigure } from "../lib/plotBuilders";
import { useJsonPayload } from "../lib/useJsonPayload";
import { PageScaffold } from "./PageScaffold";

export function InequalityPage() {
  const { segment } = useLabContext();
  const { data } = useJsonPayload<any>("generated/inequality.json");
  const report = data?.[segment] ?? data?.all;
  const figure = useMemo(() => (report ? lorenzFigure(report) : null), [report]);

  if (!report || !figure) return <p>Загружаем inequality-слой…</p>;

  return (
    <PageScaffold
      title="Inequality"
      summary="Lorenz curve и коэффициент Gini помогают быстро увидеть, насколько монетизация распределена по широкой базе, а не сосредоточена у небольшого числа плательщиков."
      aside="Чем дальше кривая от диагонали, тем сильнее выручка концентрируется у меньшей доли игроков."
    >
      <PlotPanel
        title="Lorenz curve"
        description="Это удобный способ обсудить и продуктовый риск, и справедливость экономики на одном языке."
        figure={figure}
        exportName={`lorenz-${segment}`}
        note={`Gini = ${report.gini.toFixed(3)}`}
      />
    </PageScaffold>
  );
}

