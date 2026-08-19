import { useCallback, useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { getAnalysis, analyzeQuery } from '../services/analyzeApi';
import { useToast } from '../context/ToastContext';
import StatCard from '../components/dashboard/StatCard';
import PieChartComponent from '../components/charts/PieChartComponent';
import BarChartComponent from '../components/charts/BarChartComponent';
import LineChartComponent from '../components/charts/LineChartComponent';
import AreaChartComponent from '../components/charts/AreaChartComponent';
import HistogramChart from '../components/charts/HistogramChart';
import WordCloud from '../components/charts/WordCloud';
import CommentTables from '../components/dashboard/CommentTables';
import ExportButtons from '../components/dashboard/ExportButtons';
import LoadingSkeleton from '../components/common/LoadingSkeleton';
import ErrorMessage from '../components/common/ErrorMessage';
import Button from '../components/common/Button';
import Card from '../components/common/Card';
import { SENTIMENT_COLORS } from '../utils/constants';
import './Results.css';
import '../components/dashboard/CommentTables.css';
import '../components/charts/charts.css';

function buildPieData(summary) {
  return [
    { name: 'Positive', value: summary.positive_count, color: SENTIMENT_COLORS.positive },
    { name: 'Neutral', value: summary.neutral_count, color: SENTIMENT_COLORS.neutral },
    { name: 'Negative', value: summary.negative_count, color: SENTIMENT_COLORS.negative },
  ];
}

function buildBarData(summary) {
  return [
    { name: 'Positive', count: summary.positive_count },
    { name: 'Neutral', count: summary.neutral_count },
    { name: 'Negative', count: summary.negative_count },
  ];
}

export default function Results() {
  const { id } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { showToast } = useToast();
  const [data, setData] = useState(location.state?.result ?? null);
  const [loading, setLoading] = useState(!location.state?.result);
  const [error, setError] = useState(null);
  const [retrying, setRetrying] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await getAnalysis(id);
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    if (!data) load();
  }, [data, load]);

  const handleRefresh = () => load();

  const handleRetry = async () => {
    if (!data?.query) return;
    setRetrying(true);
    try {
      const result = await analyzeQuery(data.query);
      showToast('Analysis refreshed', 'success');
      navigate(`/results/${result.id}`, { state: { result }, replace: true });
      setData(result);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setRetrying(false);
    }
  };

  if (loading) {
    return (
      <div className="results">
        <LoadingSkeleton rows={6} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="results">
        <ErrorMessage message={error} onRetry={load} />
      </div>
    );
  }

  const { summary } = data;

  return (
    <div className="results animate-fade-in">
      <header className="results__header">
        <div>
          <Link to="/" className="results__back">← New Analysis</Link>
          <h1>Analysis Results</h1>
          <p className="results__query">{data.query}</p>
          <span className="results__meta">
            {summary.total_comments} comments · {data.input_type.replace('_', ' ')} · {data.processing_time_ms}ms
          </span>
        </div>
        <div className="results__actions">
          <Button variant="secondary" onClick={handleRefresh}>Refresh</Button>
          <Button onClick={handleRetry} loading={retrying}>Retry Analysis</Button>
          <ExportButtons data={data} />
        </div>
      </header>

      <div className="results__stats">
        <StatCard label="Positive" value={`${summary.positive_percent}%`} icon="" color={SENTIMENT_COLORS.positive} />
        <StatCard label="Negative" value={`${summary.negative_percent}%`} icon="" color={SENTIMENT_COLORS.negative} />
        <StatCard label="Neutral" value={`${summary.neutral_percent}%`} icon="" color={SENTIMENT_COLORS.neutral} />
        <StatCard label="Total Comments" value={summary.total_comments} icon="" color="var(--primary)" />
        <StatCard label="Average Score" value={summary.average_compound.toFixed(3)} icon="" color="var(--secondary)" />
      </div>

      <div className="results__charts">
        <PieChartComponent data={buildPieData(summary)} title="Sentiment Breakdown" />
        <BarChartComponent data={buildBarData(summary)} title="Comment Count" dataKeys={['count']} />
        <LineChartComponent
          data={data.sentiment_trend.map((p) => ({ date: `#${p.index}`, positive: p.compound }))}
          title="Sentiment Trend"
        />
        <AreaChartComponent
          data={data.sentiment_trend.map((p) => ({ date: `#${p.index}`, positive: p.compound }))}
        />
        <HistogramChart data={data.score_distribution} />
        <Card title="Top Keywords" className="chart-card">
          <WordCloud keywords={summary.top_keywords} />
        </Card>
      </div>

      <section className="results__tables">
        <h2>Comment Details</h2>
        <CommentTables comments={data.comments} summary={summary} />
      </section>
    </div>
  );
}
