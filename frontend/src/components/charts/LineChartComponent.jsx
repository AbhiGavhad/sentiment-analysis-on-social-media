import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Card from '../common/Card';
import EmptyState from '../common/EmptyState';
import { CHART_COLORS, chartTooltipStyle } from '../../utils/chartTheme';

export default function LineChartComponent({ data, title = 'Daily Sentiment Trend' }) {
  const hasData = data?.length > 0;

  return (
    <Card title={title} className="chart-card">
      {!hasData ? (
        <EmptyState icon="📉" title="No trend data" message="Daily trends appear as you analyze more posts over time." />
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} vertical={false} />
            <XAxis dataKey="date" stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} />
            <YAxis stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} allowDecimals={false} />
            <Tooltip {...chartTooltipStyle} />
            <Legend />
            <Line type="monotone" dataKey="positive" stroke={CHART_COLORS.positive} strokeWidth={2.5} dot={{ r: 3 }} activeDot={{ r: 5 }} />
            <Line type="monotone" dataKey="negative" stroke={CHART_COLORS.negative} strokeWidth={2.5} dot={{ r: 3 }} activeDot={{ r: 5 }} />
            <Line type="monotone" dataKey="neutral" stroke={CHART_COLORS.neutral} strokeWidth={2.5} dot={{ r: 3 }} activeDot={{ r: 5 }} />
          </LineChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}
