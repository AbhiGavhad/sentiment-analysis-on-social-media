import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Card from '../common/Card';
import EmptyState from '../common/EmptyState';
import { CHART_COLORS, chartTooltipStyle } from '../../utils/chartTheme';

export default function AreaChartComponent({ data, title = 'Sentiment Trend (Area)' }) {
  const hasData = data?.length > 0;

  return (
    <Card title={title} className="chart-card">
      {!hasData ? (
        <EmptyState icon="🌊" title="No area data" message="Stacked sentiment areas fill in as history grows." />
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="positiveGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={CHART_COLORS.positive} stopOpacity={0.45} />
                <stop offset="95%" stopColor={CHART_COLORS.positive} stopOpacity={0.05} />
              </linearGradient>
              <linearGradient id="negativeGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={CHART_COLORS.negative} stopOpacity={0.45} />
                <stop offset="95%" stopColor={CHART_COLORS.negative} stopOpacity={0.05} />
              </linearGradient>
              <linearGradient id="neutralGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={CHART_COLORS.neutral} stopOpacity={0.45} />
                <stop offset="95%" stopColor={CHART_COLORS.neutral} stopOpacity={0.05} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} vertical={false} />
            <XAxis dataKey="date" stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} />
            <YAxis stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} allowDecimals={false} />
            <Tooltip {...chartTooltipStyle} />
            <Legend />
            <Area type="monotone" dataKey="positive" stackId="1" stroke={CHART_COLORS.positive} fill="url(#positiveGrad)" />
            <Area type="monotone" dataKey="negative" stackId="1" stroke={CHART_COLORS.negative} fill="url(#negativeGrad)" />
            <Area type="monotone" dataKey="neutral" stackId="1" stroke={CHART_COLORS.neutral} fill="url(#neutralGrad)" />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}
