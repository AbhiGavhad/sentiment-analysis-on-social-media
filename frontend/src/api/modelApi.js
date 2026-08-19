import apiClient from './client';

/** GET /model-info */
export const fetchModelInfo = () => apiClient.get('/model-info').then((r) => r.data);

/** POST /contact */
export const submitContact = (data) => apiClient.post('/contact', data).then((r) => r.data);
