import Card from '../common/Card';
import SentimentBadge from '../common/SentimentBadge';
import EmptyState from '../common/EmptyState';
import { truncateText, formatDate, capitalize } from '../../utils/formatters';
import './RecentAnalyses.css';

export default function RecentAnalyses({ items = [] }) {
  return (
    <Card title="Recent Analyses" subtitle="Latest sentiment predictions — dashboard auto-refreshes after each analysis.">
      {items.length === 0 ? (
        <EmptyState icon="🔍" title="No analyses yet" message="Head to Live Analysis to run your first prediction." />
      ) : (
        <ul className="recent-analyses__list">
          {items.map((item) => (
            <li key={item.id} className="recent-analyses__item">
              <div className="recent-analyses__text">
                <span className="recent-analyses__source">{capitalize(item.source.replace('_', ' '))}</span>
                <p>{truncateText(item.input_text, 80)}</p>
                <time>{formatDate(item.created_at)}</time>
              </div>
              <SentimentBadge prediction={item.prediction} confidence={item.confidence} />
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
