import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Card from '../common/Card';
import EmptyState from '../common/EmptyState';
import { chartTooltipStyle } from '../../utils/chartTheme';

export default function PieChartComponent({ data, title = 'Sentiment Distribution' }) {
  const hasData = data?.some((item) => item.value > 0);

  return (
    <Card title={title} className="chart-card">
      {!hasData ? (
        <EmptyState icon="📊" title="No data yet" message="Run a sentiment analysis to populate this chart." />
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={data}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              innerRadius={55}
              outerRadius={95}
              paddingAngle={3}
              label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
            >
              {data.map((entry) => (
                <Cell key={entry.name} fill={entry.color} stroke="transparent" />
              ))}
            </Pie>
            <Tooltip {...chartTooltipStyle} />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}
