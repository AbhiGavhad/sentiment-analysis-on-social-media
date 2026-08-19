import Card from '../common/Card';
import './StatCard.css';

export default function StatCard({ label, value, icon, color }) {
  return (
    <Card className="stat-card">
      <div className="stat-card__content">
        <span className="stat-card__icon" style={{ color }}>{icon}</span>
        <div>
          <p className="stat-card__label">{label}</p>
          <p className="stat-card__value">{value ?? '—'}</p>
        </div>
      </div>
    </Card>
  );
}
