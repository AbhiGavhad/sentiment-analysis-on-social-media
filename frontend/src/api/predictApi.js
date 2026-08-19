import apiClient from './client';

/** POST /predict */
export const predictSentiment = (text, source = 'custom_text') =>
  apiClient.post('/predict', { text, source }).then((r) => r.data);

/** POST /reddit */
export const analyzeRedditFeed = (rssUrl, limit = 10) =>
  apiClient.post('/reddit', { rss_url: rssUrl, limit }).then((r) => r.data);
