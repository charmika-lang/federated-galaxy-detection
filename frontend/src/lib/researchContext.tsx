import {
  createContext,
  useContext,
  useMemo,
  useState,
  type ReactNode
} from "react";

interface ResearchModeContextValue {
  demoMode: boolean;
  setDemoMode: (value: boolean) => void;
}

const ResearchModeContext =
  createContext<ResearchModeContextValue | undefined>(undefined);

export function ResearchModeProvider({
  children
}: {
  children: ReactNode;
}) {
  const [demoMode, setDemoMode] = useState(true);

  const value = useMemo(
    () => ({ demoMode, setDemoMode }),
    [demoMode]
  );

  return (
    <ResearchModeContext.Provider value={value}>
      {children}
    </ResearchModeContext.Provider>
  );
}

export function useResearchMode() {
  const context = useContext(ResearchModeContext);

  if (!context) {
    throw new Error(
      "useResearchMode must be used inside ResearchModeProvider"
    );
  }

  return context;
}