import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Card from '../common/Card';
import EmptyState from '../common/EmptyState';
import { CHART_COLORS, chartTooltipStyle } from '../../utils/chartTheme';

export default function BarChartComponent({
  data,
  title = 'Bar Chart',
  dataKeys = ['positive', 'negative', 'neutral'],
}) {
  const hasData = data?.length > 0 && data.some((row) => dataKeys.some((key) => row[key] > 0));

  const xKey = data?.[0]?.source ? 'source' : data?.[0]?.range ? 'range' : 'name';
  const colors = { positive: CHART_COLORS.positive, negative: CHART_COLORS.negative, neutral: CHART_COLORS.neutral, count: CHART_COLORS.accent };

  return (
    <Card title={title} className="chart-card">
      {!hasData ? (
        <EmptyState icon="📈" title="No data yet" message="Chart data appears after predictions are stored." />
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data} barCategoryGap="20%">
            <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} vertical={false} />
            <XAxis dataKey={xKey} stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} />
            <YAxis stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} allowDecimals={false} />
            <Tooltip {...chartTooltipStyle} />
            <Legend />
            {dataKeys.map((key) => (
              <Bar key={key} dataKey={key} fill={colors[key] || CHART_COLORS.accent} radius={[6, 6, 0, 0]} />
            ))}
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}
