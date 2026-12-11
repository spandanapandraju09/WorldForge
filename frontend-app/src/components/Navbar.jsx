import { useState } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import { Menu, Orbit, Rocket, X } from 'lucide-react';
import Button from './Button';

/**
 * Clean white sticky navigation bar with WorldForge logo, AI badge, and active lavender highlights.
 */
export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();

  const handleSectionLink = (sectionId) => {
    setMobileOpen(false);
    if (location.pathname !== '/') {
      navigate(`/#${sectionId}`);
      return;
    }
    const el = document.getElementById(sectionId);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  };

  return (
    <header className="wf-navbar">
      <div className="wf-container wf-navbar__inner">
        <Link to="/" className="wf-brand" aria-label="WorldForge Home" onClick={() => setMobileOpen(false)}>
          <span className="wf-brand__mark" aria-hidden="true">
            <Orbit size={20} />
          </span>
          <span>WorldForge</span>
          <span className="wf-brand__tag">AI</span>
        </Link>

        <nav className="wf-nav-links" aria-label="Primary navigation">
          <NavLink
            to="/"
            end
            className={({ isActive }) => `wf-nav-link ${isActive && !location.hash ? 'is-active' : ''}`}
          >
            Home
          </NavLink>
          <NavLink
            to="/dashboard"
            className={({ isActive }) => `wf-nav-link ${isActive ? 'is-active' : ''}`}
          >
            Simulator
          </NavLink>
          <button
            type="button"
            className={`wf-nav-link ${location.hash === '#how-it-works' ? 'is-active' : ''}`}
            style={{ background: location.hash === '#how-it-works' ? undefined : 'transparent', border: 'none' }}
            onClick={() => handleSectionLink('how-it-works')}
          >
            How It Works
          </button>
          <button
            type="button"
            className={`wf-nav-link ${location.hash === '#about' ? 'is-active' : ''}`}
            style={{ background: location.hash === '#about' ? undefined : 'transparent', border: 'none' }}
            onClick={() => handleSectionLink('about')}
          >
            About
          </button>
        </nav>

        <div className="wf-navbar__actions">
          <div className="wf-navbar__cta">
            <Button variant="primary" size="sm" onClick={() => navigate('/upload')}>
              <Rocket size={15} aria-hidden="true" />
              Launch Simulator
            </Button>
          </div>
          <button
            type="button"
            className="wf-mobile-toggle"
            aria-label={mobileOpen ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={mobileOpen}
            onClick={() => setMobileOpen((prev) => !prev)}
          >
            {mobileOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>

      {/* Responsive Mobile Navigation Drawer */}
      <div className={`wf-mobile-menu ${mobileOpen ? 'is-open' : ''}`}>
        <NavLink
          to="/"
          end
          className={({ isActive }) => `wf-nav-link ${isActive ? 'is-active' : ''}`}
          onClick={() => setMobileOpen(false)}
        >
          Home
        </NavLink>
        <NavLink
          to="/dashboard"
          className={({ isActive }) => `wf-nav-link ${isActive ? 'is-active' : ''}`}
          onClick={() => setMobileOpen(false)}
        >
          Simulator
        </NavLink>
        <button
          type="button"
          className="wf-nav-link"
          style={{ textAlign: 'left', background: 'transparent', border: 'none' }}
          onClick={() => handleSectionLink('how-it-works')}
        >
          How It Works
        </button>
        <button
          type="button"
          className="wf-nav-link"
          style={{ textAlign: 'left', background: 'transparent', border: 'none' }}
          onClick={() => handleSectionLink('about')}
        >
          About
        </button>
        <Button
          variant="primary"
          size="sm"
          style={{ marginTop: '0.45rem' }}
          onClick={() => {
            setMobileOpen(false);
            navigate('/upload');
          }}
        >
          <Rocket size={15} aria-hidden="true" />
          Launch Simulator
        </Button>
      </div>
    </header>
  );
}
