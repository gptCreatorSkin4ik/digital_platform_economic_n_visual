import { Navigate, Route, Routes } from "react-router-dom";
import { LabProvider } from "./context";
import { Shell } from "./components/Shell";
import { useJsonPayload } from "./lib/useJsonPayload";
import { AboutPage } from "./pages/AboutPage";
import { ConversionsPage } from "./pages/ConversionsPage";
import { FlowsPage } from "./pages/FlowsPage";
import { InequalityPage } from "./pages/InequalityPage";
import { LtvPage } from "./pages/LtvPage";
import { RetentionPage } from "./pages/RetentionPage";
import type { MetaPayload } from "./types";

export function App() {
  const { data, error } = useJsonPayload<MetaPayload>("generated/meta.json");

  if (error) {
    return <p>{error}</p>;
  }

  if (!data) {
    return <p>Подгружаем аналитические payloads…</p>;
  }

  return (
    <LabProvider>
      <Routes>
        <Route path="/" element={<Shell meta={data} />}>
          <Route index element={<Navigate to="/conversions" replace />} />
          <Route path="conversions" element={<ConversionsPage />} />
          <Route path="retention" element={<RetentionPage />} />
          <Route path="ltv" element={<LtvPage />} />
          <Route path="inequality" element={<InequalityPage />} />
          <Route path="flows" element={<FlowsPage />} />
          <Route path="about" element={<AboutPage />} />
        </Route>
      </Routes>
    </LabProvider>
  );
}

