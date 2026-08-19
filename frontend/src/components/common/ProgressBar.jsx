import './ProgressBar.css';

export default function ProgressBar({ progress, label, indeterminate = false }) {
  return (
    <div
      className={`progress-bar${indeterminate ? ' progress-bar--indeterminate' : ''}`}
      role="progressbar"
      aria-valuenow={indeterminate ? undefined : progress}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-busy={indeterminate || undefined}
    >
      {label && <p className="progress-bar__label">{label}</p>}
      <div className="progress-bar__track">
        <div
          className="progress-bar__fill"
          style={indeterminate ? undefined : { width: `${progress}%` }}
        />
      </div>
      {!indeterminate && <span className="progress-bar__percent">{progress}%</span>}
    </div>
  );
}
