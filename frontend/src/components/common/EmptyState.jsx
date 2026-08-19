import './EmptyState.css';

export default function EmptyState({ icon = '📭', title, message }) {
  return (
    <div className="empty-state">
      <span className="empty-state__icon">{icon}</span>
      <h3>{title}</h3>
      {message && <p>{message}</p>}
    </div>
  );
}
