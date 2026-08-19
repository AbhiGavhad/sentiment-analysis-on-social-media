/** Shared Recharts theme tokens */
export const CHART_COLORS = {
  positive: '#16a34a',
  negative: '#dc2626',
  neutral: '#64748b',
  accent: '#2563eb',
  grid: 'rgba(148, 163, 184, 0.2)',
};

export const chartTooltipStyle = {
  contentStyle: {
    background: 'var(--bg-surface, #fff)',
    border: '1px solid var(--border-light, #e2e8f0)',
    borderRadius: '10px',
    color: 'var(--text-primary, #1e293b)',
    fontSize: '13px',
    boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
  },
  itemStyle: { color: 'var(--text-secondary, #475569)' },
  labelStyle: { color: 'var(--text-muted, #94a3b8)', marginBottom: '4px' },
};
