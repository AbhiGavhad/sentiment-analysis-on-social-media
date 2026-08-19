import './Input.css';

export default function Input({ label, error, className = '', ...props }) {
  return (
    <div className={`input-group ${className}`}>
      {label && <label className="input-group__label">{label}</label>}
      <input className={`input-group__input ${error ? 'input-group__input--error' : ''}`} {...props} />
      {error && <span className="input-group__error">{error}</span>}
    </div>
  );
}
