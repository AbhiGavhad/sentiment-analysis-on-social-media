import { NavLink } from 'react-router-dom';
import { useTheme } from '../../context/ThemeContext';
import './Navbar.css';

export default function Navbar() {
  const { theme, toggleTheme } = useTheme();

  return (
    <nav className="navbar glass">
      <NavLink to="/" className="navbar__brand">Sentiment</NavLink>

      <div className="navbar__right">
        <NavLink to="/history" className={({ isActive }) => `navbar__link ${isActive ? 'active' : ''}`}>
          History
        </NavLink>
        <button type="button" className="navbar__theme-btn" onClick={toggleTheme} aria-label="Toggle theme">
          {theme === 'light' ? '◐' : '◑'}
        </button>
      </div>
    </nav>
  );
}
