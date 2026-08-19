import { useCallback, useEffect, useState } from 'react';
import { fetchDashboard } from '../api/dashboardApi';
import { useDashboardRefresh } from '../context/DashboardRefreshContext';

/**
 * Hook for dashboard data with polling and post-prediction refresh.
 * @param {number} refreshInterval - Polling interval in ms (0 = disabled)
 */
export function useDashboard(refreshInterval = 30000) {
  const { refreshKey } = useDashboardRefresh();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const refresh = useCallback(async () => {
    try {
      setError(null);
      const result = await fetchDashboard();
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh, refreshKey]);

  useEffect(() => {
    if (refreshInterval <= 0) return undefined;
    const id = setInterval(refresh, refreshInterval);
    return () => clearInterval(id);
  }, [refresh, refreshInterval, refreshKey]);

  return { data, loading, error, refresh };
}
