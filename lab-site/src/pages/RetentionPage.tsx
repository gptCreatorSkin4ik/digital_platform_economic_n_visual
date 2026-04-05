import { useMemo } from "react";
import { PlotPanel } from "../components/PlotPanel";
import { useLabContext } from "../context";
import { hazardFigure, retentionFigure } from "../lib/plotBuilders";
import { useJsonPayload } from "../lib/useJsonPayload";
import { PageScaffold } from "./PageScaffold";

export function RetentionPage() {
  const { segment } = useLabContext();
  const { data } = useJsonPayload<any>("generated/retention.json");
  const report = data?.[segment] ?? data?.all;

  const retention = useMemo(() => (report ? retentionFigure(report) : null), [report]);
  const hazard = useMemo(() => (report ? hazardFigure(report) : null), [report]);

  if (!report || !retention || !hazard) return <p>Загружаем retention-слой…</p>;

  const checkpoints = Object.entries(report.survival_points)
    .map(([day, value]) => `D${day}: ${(Number(value) * 100).toFixed(1)}%`)
    .join(" · ");

  return (
    <PageScaffold
      title="Retention"
      summary="Kaplan–Meier учитывает цензурирование и поэтому показывает более честную картину удержания, чем простой exact-day cutoff."
      aside="Разница между survival и classical retention особенно важна у свежих когорт, где часть игроков ещё просто не успела дожить до контрольного дня."
    >
      <PlotPanel
        title="Kaplan–Meier curve"
        description="Survival-функция даёт непрерывную картину удержания и одновременно сохраняет D1/D7/D30 как читаемые ориентиры."
        figure={retention}
        exportName={`retention-${segment}`}
        note={checkpoints}
      />
      <PlotPanel
        title="Hazard proxy"
        description="Hazard-proxy помогает увидеть, на каких днях churn внутри risk set нарастает сильнее всего."
        figure={hazard}
        exportName={`hazard-${segment}`}
      />
    </PageScaffold>
  );
}

