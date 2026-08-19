import apiClient from '../api/client';

export async function analyzeQuery(query) {
  const { data } = await apiClient.post('/analyze', { query }, { timeout: 120000 });
  return data;
}

export async function getAnalysis(id) {
  const { data } = await apiClient.get(`/analyze/${id}`);
  return data;
}

export async function getHistory(page = 1, pageSize = 10) {
  const { data } = await apiClient.get('/history', { params: { page, page_size: pageSize } });
  return data;
}

export async function deleteAnalysis(id) {
  const { data } = await apiClient.delete(`/history/${id}`);
  return data;
}

export async function checkHealth() {
  const { data } = await apiClient.get('/health');
  return data;
}
