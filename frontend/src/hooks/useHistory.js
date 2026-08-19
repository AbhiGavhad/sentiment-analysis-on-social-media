import { useCallback, useEffect, useState } from 'react';
import { deleteHistoryRecord, fetchHistory } from '../api/historyApi';

/**
 * Hook for paginated history with search, filter, and delete.
 */
export function useHistory(initialParams = {}) {
  const [params, setParams] = useState({ page: 1, page_size: 10, ...initialParams });
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await fetchHistory(params);
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [params]);

  useEffect(() => {
    load();
  }, [load]);

  const updateParams = (updates) => setParams((prev) => ({ ...prev, ...updates }));

  const remove = async (id) => {
    await deleteHistoryRecord(id);
    await load();
  };

  return { data, loading, error, params, updateParams, remove, refresh: load };
}
