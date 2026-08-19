import apiClient from './client';

/** GET /history */
export const fetchHistory = (params = {}) =>
  apiClient.get('/history', { params }).then((r) => r.data);

/** DELETE /history/{id} */
export const deleteHistoryRecord = (id) =>
  apiClient.delete(`/history/${id}`).then((r) => r.data);
