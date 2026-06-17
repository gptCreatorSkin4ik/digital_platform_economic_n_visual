import { useMemo, useState } from "react";
import { PlotPanel } from "../components/PlotPanel";
import { useLabContext } from "../context";
import { conversionFigure, posteriorFigure } from "../lib/plotBuilders";
import { useJsonPayload } from "../lib/useJsonPayload";
import { PageScaffold } from "./PageScaffold";

export function ConversionsPage() {
  const { segment } = useLabContext();
  const { data } = useJsonPayload<any>("generated/conversions.json");
  const [method, setMethod] = useState<"wilson" | "clopper">("wilson");
  const report = data?.[segment] ?? data?.all;

  const interval = useMemo(() => (report ? conversionFigure(report, method) : null), [report, method]);
  const posterior = useMemo(() => (report ? posteriorFigure(report) : null), [report]);

  if (!report || !interval || !posterior) return <p>Загружаем конверсионный слой…</p>;

  return (
    <PageScaffold
      title="Conversions"
      summary="Смотрим на точечную оценку, частотный интервал и Beta–Bernoulli постериор одновременно, чтобы lift не отрывался от неопределённости."
      aside="Если интервалы и постериоры широко перекрываются, разница ещё не отделилась от шума даже при заметном point estimate."
    >
      <div className="inline-controls">
        <button className={method === "wilson" ? "active" : ""} onClick={() => setMethod("wilson")}>
          Wilson
        </button>
        <button className={method === "clopper" ? "active" : ""} onClick={() => setMethod("clopper")}>
          Clopper–Pearson
        </button>
      </div>
      <PlotPanel
        title="Точечные оценки и интервалы"
        description="Частотный слой помогает быстро увидеть, насколько различие между A и B устойчиво к выборочному шуму."
        figure={interval}
        exportName={`conversions-${segment}-${method}`}
      />
      <PlotPanel
        title="Bayesian posterior"
        description="Beta(1,1) prior и постериоры A/B показывают уже не один lift, а целое распределение правдоподобных конверсий."
        figure={posterior}
        exportName={`posterior-${segment}`}
        note={`P(θB > θA) = ${(report.posterior.probability_superiority * 100).toFixed(1)}%`}
      />
    </PageScaffold>
  );
}

