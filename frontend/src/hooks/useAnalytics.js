import { useCallback, useEffect, useState } from 'react';
import { fetchAnalytics } from '../api/analyticsApi';
import { useDashboardRefresh } from '../context/DashboardRefreshContext';

export function useAnalytics(days = 30) {
  const { refreshKey } = useDashboardRefresh();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const refresh = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await fetchAnalytics(days);
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [days]);

  useEffect(() => {
    refresh();
  }, [refresh, refreshKey]);

  return { data, loading, error, refresh };
}
