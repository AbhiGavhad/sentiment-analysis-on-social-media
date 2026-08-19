import apiClient from './client';

/** GET /analytics */
export const fetchAnalytics = (days = 30) =>
  apiClient.get('/analytics', { params: { days } }).then((r) => r.data);
