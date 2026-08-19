import apiClient from './client';

/** GET /dashboard */
export const fetchDashboard = () => apiClient.get('/dashboard').then((r) => r.data);
