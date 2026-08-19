import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getHistory, deleteAnalysis } from '../services/analyzeApi';
import { useToast } from '../context/ToastContext';
import LoadingSkeleton from '../components/common/LoadingSkeleton';
import ErrorMessage from '../components/common/ErrorMessage';
import Button from '../components/common/Button';
import './History.css';

export default function History() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const { showToast } = useToast();

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await getHistory(page);
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [page]);

  const handleDelete = async (id) => {
    try {
      await deleteAnalysis(id);
      showToast('Analysis deleted', 'success');
      load();
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  if (loading && !data) return <div className="history"><LoadingSkeleton rows={5} /></div>;
  if (error) return <div className="history"><ErrorMessage message={error} onRetry={load} /></div>;

  return (
    <div className="history animate-fade-in">
      <header className="history__header">
        <h1>Search History</h1>
        <Link to="/"><Button variant="secondary">New Analysis</Button></Link>
      </header>

      {!data?.items?.length ? (
        <p className="history__empty">No analyses yet. Run your first search from the home page.</p>
      ) : (
        <div className="history__list">
          {data.items.map((item) => (
            <article key={item.id} className="history__item glass">
              <div className="history__item-main">
                <Link to={`/results/${item.id}`} className="history__query">{item.query}</Link>
                <span className="history__meta">
                  {item.total_comments} comments · {item.input_type.replace('_', ' ')} · {new Date(item.created_at).toLocaleDateString()}
                </span>
                <div className="history__bars">
                  <span className="history__bar history__bar--pos" style={{ width: `${item.positive_percent}%` }} />
                  <span className="history__bar history__bar--neu" style={{ width: `${item.neutral_percent}%` }} />
                  <span className="history__bar history__bar--neg" style={{ width: `${item.negative_percent}%` }} />
                </div>
              </div>
              <div className="history__item-actions">
                <Link to={`/results/${item.id}`}><Button size="sm">View</Button></Link>
                <Button size="sm" variant="secondary" onClick={() => handleDelete(item.id)}>Delete</Button>
              </div>
            </article>
          ))}
        </div>
      )}

      {data && data.total_pages > 1 && (
        <div className="history__pagination">
          <Button variant="secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Previous</Button>
          <span>Page {page} of {data.total_pages}</span>
          <Button variant="secondary" disabled={page >= data.total_pages} onClick={() => setPage((p) => p + 1)}>Next</Button>
        </div>
      )}
    </div>
  );
}
