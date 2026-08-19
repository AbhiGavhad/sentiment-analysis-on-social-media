import SentimentBadge from '../common/SentimentBadge';
import './CommentTables.css';

function CommentTableSection({ title, comments, showAll = false }) {
  if (!comments?.length) {
    return (
      <div className="comment-table">
        <h3>{title}</h3>
        <p className="comment-table__empty">No comments in this category</p>
      </div>
    );
  }

  return (
    <div className="comment-table">
      <h3>{title}</h3>
      <div className="comment-table__scroll">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Comment</th>
              <th>Score</th>
              <th>Label</th>
            </tr>
          </thead>
          <tbody>
            {comments.map((c, i) => (
              <tr key={`${c.compound_score}-${i}-${c.text.slice(0, 20)}`}>
                <td className="comment-table__num">{i + 1}</td>
                <td className="comment-table__text">{c.text}</td>
                <td>{c.compound_score.toFixed(3)}</td>
                <td>
                  <SentimentBadge prediction={c.predicted_label} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function CommentTables({ comments, summary }) {
  const positive = [...comments]
    .filter((c) => c.predicted_label === 'positive')
    .sort((a, b) => b.compound_score - a.compound_score);

  const negative = [...comments]
    .filter((c) => c.predicted_label === 'negative')
    .sort((a, b) => a.compound_score - b.compound_score);

  const neutral = [...comments].filter((c) => c.predicted_label === 'neutral');

  return (
    <div className="comment-tables">
      <CommentTableSection
        title={`All Analyzed Comments (${comments.length})`}
        comments={comments}
        showAll
      />

      <CommentTableSection title={`Positive Comments (${positive.length})`} comments={positive} />
      <CommentTableSection title={`Negative Comments (${negative.length})`} comments={negative} />
      <CommentTableSection title={`Neutral Comments (${neutral.length})`} comments={neutral} />

      {summary?.most_positive_comment && (
        <div className="comment-table comment-table--highlight">
          <h3>Highest Positive Score</h3>
          <p className="comment-table__full-text">{summary.most_positive_comment.text}</p>
          <span>Score: {summary.most_positive_comment.compound_score.toFixed(3)}</span>
        </div>
      )}

      {summary?.most_negative_comment && (
        <div className="comment-table comment-table--highlight comment-table--negative">
          <h3>Highest Negative Score</h3>
          <p className="comment-table__full-text">{summary.most_negative_comment.text}</p>
          <span>Score: {summary.most_negative_comment.compound_score.toFixed(3)}</span>
        </div>
      )}
    </div>
  );
}
