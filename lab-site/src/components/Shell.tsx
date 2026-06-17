import { NavLink, Outlet } from "react-router-dom";
import type { MetaPayload } from "../types";
import { useLabContext } from "../context";

type ShellProps = {
  meta: MetaPayload;
};

export function Shell({ meta }: ShellProps) {
  const { segment, setSegment } = useLabContext();

  return (
    <div className="site-shell">
      <header className="site-header">
        <div>
          <p className="eyebrow">Static mini-site</p>
          <h1>Лаборатория экономики игр</h1>
          <p className="header-copy">
            Конверсии, удержание, LTV и ресурсы собраны в одну наглядную, воспроизводимую исследовательскую поверхность.
          </p>
        </div>
        <div className="header-controls">
          <label htmlFor="segment-select">Сегмент</label>
          <select id="segment-select" value={segment} onChange={(event) => setSegment(event.target.value)}>
            {meta.segments.map((value) => (
              <option key={value} value={value}>
                {value}
              </option>
            ))}
          </select>
        </div>
      </header>

      <nav className="site-nav">
        {[
          ["Конверсии", "/conversions"],
          ["Retention", "/retention"],
          ["LTV", "/ltv"],
          ["Inequality", "/inequality"],
          ["Flows", "/flows"],
          ["About", "/about"],
        ].map(([label, href]) => (
          <NavLink key={href} to={href} className={({ isActive }) => (isActive ? "nav-pill active" : "nav-pill")}>
            {label}
          </NavLink>
        ))}
      </nav>

      <main className="site-main">
        <Outlet />
      </main>
    </div>
  );
}

