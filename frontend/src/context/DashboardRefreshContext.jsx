import { createContext, useCallback, useContext, useState } from 'react';

const DashboardRefreshContext = createContext(null);

export function DashboardRefreshProvider({ children }) {
  const [refreshKey, setRefreshKey] = useState(0);

  const notifyPrediction = useCallback(() => {
    setRefreshKey((key) => key + 1);
  }, []);

  return (
    <DashboardRefreshContext.Provider value={{ refreshKey, notifyPrediction }}>
      {children}
    </DashboardRefreshContext.Provider>
  );
}

export function useDashboardRefresh() {
  const ctx = useContext(DashboardRefreshContext);
  if (!ctx) {
    throw new Error('useDashboardRefresh must be used within DashboardRefreshProvider');
  }
  return ctx;
}
