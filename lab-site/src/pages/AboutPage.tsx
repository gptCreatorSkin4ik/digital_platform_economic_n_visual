export function AboutPage() {
  return (
    <div className="about-page">
      <p className="eyebrow">Methodology</p>
      <h2>Как это воспроизвести</h2>
      <p>
        Мини-сайт не считает метрики в браузере. Перед сборкой Python-слой читает синтетический dataset,
        считает conversion intervals, Beta–Bernoulli posteriors, Kaplan–Meier retention, Lorenz/Gini,
        Monte Carlo LTV и Sankey links, а затем сохраняет JSON в <code>lab-site/public/generated/</code>.
      </p>
      <p>
        Это важно по двум причинам: формулы живут в одном месте и не расходятся между сайтом, Dash и
        Word-статьёй, а сами графики можно экспортировать и сравнивать без ручной пересборки цифр.
      </p>
      <section className="text-columns">
        <div>
          <h3>Команды</h3>
          <ul>
            <li><code>python -m data.generate_demo_data</code></li>
            <li><code>python -m game_econ_lab.site_payloads</code></li>
            <li><code>npm --prefix lab-site install</code></li>
            <li><code>npm --prefix lab-site run build</code></li>
          </ul>
        </div>
        <div>
          <h3>Что внутри</h3>
          <ul>
            <li>Wilson + Clopper–Pearson для конверсий</li>
            <li>Beta–Bernoulli для A/B posterior layer</li>
            <li>Kaplan–Meier survival с цензурированием</li>
            <li>Lorenz / Gini по тратам</li>
            <li>Monte Carlo LTV/ROI distribution</li>
            <li>Sankey по taps / sinks</li>
          </ul>
        </div>
      </section>
    </div>
  );
}

