import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import PageHeader from '../components/common/PageHeader';
import Button from '../components/common/Button';
import StatCard from '../components/dashboard/StatCard';
import RecentAnalyses from '../components/dashboard/RecentAnalyses';
import PieChartComponent from '../components/charts/PieChartComponent';
import BarChartComponent from '../components/charts/BarChartComponent';
import LineChartComponent from '../components/charts/LineChartComponent';
import AreaChartComponent from '../components/charts/AreaChartComponent';
import { useDashboard } from '../hooks/useDashboard';
import { useAnalytics } from '../hooks/useAnalytics';
import './Dashboard.css';
import '../components/charts/charts.css';

export default function Dashboard() {
  const { data, loading, error, refresh } = useDashboard(30000);
  const { data: analytics, loading: analyticsLoading } = useAnalytics(30);

  if (loading && !data) return <LoadingSpinner message="Loading dashboard..." />;
  if (error) return <ErrorMessage message={error} onRetry={refresh} />;

  return (
    <div className="dashboard animate-fade-in">
      <PageHeader
        title="Dashboard"
        subtitle="Real-time overview of sentiment analysis performance and trends."
        actions={
          <Button variant="secondary" onClick={refresh} loading={loading}>
            Refresh
          </Button>
        }
      />

      <div className="dashboard__stats">
        <StatCard label="Total Posts" value={data?.total_posts ?? 0} icon="📝" color="var(--accent)" />
        <StatCard label="Positive" value={data?.positive_count ?? 0} icon="😊" color="var(--positive)" />
        <StatCard label="Negative" value={data?.negative_count ?? 0} icon="😞" color="var(--negative)" />
        <StatCard label="Neutral" value={data?.neutral_count ?? 0} icon="😐" color="var(--neutral)" />
        <StatCard
          label="Model Accuracy"
          value={data?.accuracy != null ? `${(data.accuracy * 100).toFixed(1)}%` : '—'}
          icon="🎯"
          color="var(--primary)"
        />
        <StatCard
          label="Avg Processing"
          value={data?.avg_processing_time_ms != null ? `${data.avg_processing_time_ms.toFixed(0)}ms` : '—'}
          icon="⚡"
          color="var(--secondary)"
        />
      </div>

      <div className="dashboard__charts">
        {analyticsLoading && !analytics ? (
          <LoadingSpinner message="Loading charts..." />
        ) : (
          <>
            <PieChartComponent data={analytics?.sentiment_distribution ?? []} />
            <BarChartComponent data={analytics?.source_breakdown ?? []} title="Source Breakdown" />
            <LineChartComponent data={analytics?.daily_trend ?? []} title="Daily Sentiment Trend" />
            <AreaChartComponent data={analytics?.daily_trend ?? []} />
            <BarChartComponent
              data={analytics?.confidence_distribution ?? []}
              title="Confidence Distribution"
              dataKeys={['count']}
            />
          </>
        )}
      </div>

      <RecentAnalyses items={data?.recent_analyses ?? []} />
    </div>
  );
}
