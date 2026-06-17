import type { PropsWithChildren } from "react";

type PageScaffoldProps = PropsWithChildren<{
  title: string;
  summary: string;
  aside: string;
}>;

export function PageScaffold({ title, summary, aside, children }: PageScaffoldProps) {
  return (
    <div className="page-grid">
      <aside className="page-aside">
        <p className="eyebrow">Method</p>
        <h2>{title}</h2>
        <p>{summary}</p>
        <p className="aside-note">{aside}</p>
      </aside>
      <div className="page-content">{children}</div>
    </div>
  );
}

