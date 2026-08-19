import './LoadingSkeleton.css';

export default function LoadingSkeleton({ rows = 3 }) {
  return (
    <div className="skeleton">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="skeleton__row" style={{ animationDelay: `${i * 0.1}s` }} />
      ))}
    </div>
  );
}
