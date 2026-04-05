import { createContext, useContext, useMemo, useState } from "react";
import type { PropsWithChildren } from "react";

type LabContextValue = {
  segment: string;
  setSegment: (value: string) => void;
};

const LabContext = createContext<LabContextValue | null>(null);

export function LabProvider({ children }: PropsWithChildren) {
  const [segment, setSegment] = useState("all");
  const value = useMemo(() => ({ segment, setSegment }), [segment]);
  return <LabContext.Provider value={value}>{children}</LabContext.Provider>;
}

export function useLabContext() {
  const context = useContext(LabContext);
  if (!context) {
    throw new Error("Lab context is missing.");
  }
  return context;
}

