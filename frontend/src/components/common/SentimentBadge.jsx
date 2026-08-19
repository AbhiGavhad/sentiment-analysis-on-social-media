import { SENTIMENT_COLORS, SENTIMENT_EMOJI } from '../../utils/constants';
import './SentimentBadge.css';

export default function SentimentBadge({ prediction, showEmoji = true, confidence }) {
  const emoji = SENTIMENT_EMOJI[prediction] || '😐';
  const color = SENTIMENT_COLORS[prediction] || '#6b7280';

  return (
    <span className="sentiment-badge" style={{ '--badge-color': color }}>
      {showEmoji && <span className="sentiment-badge__emoji">{emoji}</span>}
      <span className="sentiment-badge__label">{prediction}</span>
      {confidence != null && (
        <span className="sentiment-badge__confidence">{(confidence * 100).toFixed(0)}%</span>
      )}
    </span>
  );
}
