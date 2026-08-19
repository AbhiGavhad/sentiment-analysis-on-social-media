import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { analyzeQuery } from '../services/analyzeApi';
import ProgressBar from '../components/common/ProgressBar';
import './Home.css';

const FETCH_CAP = 55;
const ANALYZE_CAP = 80;

export default function Home() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [stage, setStage] = useState('fetch');
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const { showToast } = useToast();

  useEffect(() => {
    if (!loading) {
      setProgress(0);
      setStage('fetch');
      return undefined;
    }

    setProgress(8);
    const interval = setInterval(() => {
      setProgress((p) => {
        if (p >= ANALYZE_CAP) return p;
        const cap = stage === 'fetch' ? FETCH_CAP : ANALYZE_CAP;
        const step = stage === 'fetch' ? 6 + Math.random() * 8 : 2 + Math.random() * 4;
        return Math.min(p + step, cap);
      });
    }, 600);

    return () => clearInterval(interval);
  }, [loading, stage]);

  useEffect(() => {
    if (!loading) return undefined;
    const timer = setTimeout(() => setStage('analyze'), 3500);
    return () => clearTimeout(timer);
  }, [loading]);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) return;

    setLoading(true);
    try {
      const result = await analyzeQuery(trimmed);
      setProgress(100);
      showToast(`Analyzed ${result.summary.total_comments} posts`, 'success');
      navigate(`/results/${result.id}`, { state: { result } });
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  const indeterminate = progress >= ANALYZE_CAP && loading;
  const progressLabel =
    stage === 'fetch'
      ? 'Fetching up to 25 Reddit posts…'
      : 'Running sentiment analysis (BERT + VADER + ML)…';

  return (
    <div className="home-minimal">
      <button
        type="button"
        className="home-minimal__theme"
        onClick={toggleTheme}
        aria-label="Toggle theme"
      >
        {theme === 'light' ? '◐' : '◑'}
      </button>

      <main className="home-minimal__content">
        <h1 className="home-minimal__title">Sentiment Analysis</h1>

        <form className="home-minimal__form glass" onSubmit={handleAnalyze}>
          <input
            type="text"
            className="home-minimal__input"
            placeholder="Keyword, Reddit URL, or X URL"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            disabled={loading}
            autoFocus
          />
          <button type="submit" className="home-minimal__btn" disabled={loading || !query.trim()}>
            {loading ? 'Analyzing…' : 'Analyze'}
          </button>
        </form>

        {loading && (
          <ProgressBar
            progress={Math.round(progress)}
            label={progressLabel}
            indeterminate={indeterminate}
          />
        )}
      </main>
    </div>
  );
}
