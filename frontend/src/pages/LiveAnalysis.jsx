import { useState } from 'react';
import { Link } from 'react-router-dom';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Input from '../components/common/Input';
import PageHeader from '../components/common/PageHeader';
import SentimentBadge from '../components/common/SentimentBadge';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import { predictSentiment, analyzeRedditFeed } from '../api/predictApi';
import { useDashboardRefresh } from '../context/DashboardRefreshContext';
import { formatConfidence, truncateText } from '../utils/formatters';
import './LiveAnalysis.css';

const SAMPLE_TEXTS = [
  'I absolutely love this new machine learning project!',
  'Terrible experience, would not recommend at all.',
  'Just checking social media feeds today.',
];

export default function LiveAnalysis() {
  const { notifyPrediction } = useDashboardRefresh();
  const [mode, setMode] = useState('text');
  const [text, setText] = useState('');
  const [rssUrl, setRssUrl] = useState('https://www.reddit.com/r/MachineLearning/.rss');
  const [result, setResult] = useState(null);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    setResults([]);

    try {
      if (mode === 'text') {
        const res = await predictSentiment(text);
        setResult(res);
      } else {
        const res = await analyzeRedditFeed(rssUrl);
        setResults(res.results);
      }
      notifyPrediction();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="live-analysis animate-fade-in">
      <PageHeader
        title="Live Sentiment Analysis"
        subtitle="Analyze custom text or fetch posts from a Reddit RSS feed using TF-IDF + Logistic Regression with VADER."
      />

      <div className="live-analysis__tabs">
        <button type="button" className={mode === 'text' ? 'active' : ''} onClick={() => setMode('text')}>
          Custom Text
        </button>
        <button type="button" className={mode === 'reddit' ? 'active' : ''} onClick={() => setMode('reddit')}>
          Reddit RSS
        </button>
      </div>

      <Card title={mode === 'text' ? 'Enter Text' : 'Reddit RSS Feed'}>
        {mode === 'text' ? (
          <>
            <textarea
              className="live-analysis__textarea"
              placeholder="Type or paste social media text to analyze..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={6}
            />
            <div className="live-analysis__samples">
              <span>Try a sample:</span>
              {SAMPLE_TEXTS.map((sample) => (
                <button key={sample} type="button" className="live-analysis__sample-btn" onClick={() => setText(sample)}>
                  {truncateText(sample, 42)}
                </button>
              ))}
            </div>
          </>
        ) : (
          <Input
            label="Reddit RSS URL"
            placeholder="https://www.reddit.com/r/python/.rss"
            value={rssUrl}
            onChange={(e) => setRssUrl(e.target.value)}
          />
        )}

        <div className="live-analysis__actions">
          <Button
            onClick={handleAnalyze}
            loading={loading}
            disabled={mode === 'text' ? !text.trim() : !rssUrl.trim()}
          >
            Analyze Sentiment
          </Button>
          <Link to="/dashboard">
            <Button variant="secondary">View Dashboard</Button>
          </Link>
        </div>
      </Card>

      {loading && <LoadingSpinner message="Running ML pipeline..." />}
      {error && <ErrorMessage message={error} />}

      {result && (
        <Card title="Analysis Result" className="live-analysis__result glass-highlight">
          <div className="live-analysis__emoji">{result.emoji}</div>
          <h2 className="live-analysis__prediction">{result.prediction}</h2>
          <SentimentBadge prediction={result.prediction} confidence={result.confidence} />
          <div className="live-analysis__metrics">
            <div>
              <span className="live-analysis__metric-label">Confidence</span>
              <strong>{formatConfidence(result.confidence)}</strong>
            </div>
            <div>
              <span className="live-analysis__metric-label">VADER Score</span>
              <strong>{result.vader_compound?.toFixed(3) ?? '—'}</strong>
            </div>
            <div>
              <span className="live-analysis__metric-label">Processing</span>
              <strong>{result.processing_time_ms?.toFixed(1)}ms</strong>
            </div>
          </div>
        </Card>
      )}

      {results.length > 0 && (
        <div className="live-analysis__results-list">
          <h2 className="live-analysis__results-title">Reddit Posts Analyzed ({results.length})</h2>
          {results.map((r) => (
            <Card key={r.id} className="live-analysis__result-item">
              <p className="live-analysis__result-text">{truncateText(r.input_text, 160)}</p>
              <div className="live-analysis__result-meta">
                <SentimentBadge prediction={r.prediction} confidence={r.confidence} />
                <span>{formatConfidence(r.confidence)} · {r.processing_time_ms?.toFixed(0)}ms</span>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
