import { Link } from 'react-router-dom';
import {
  Columns2,
  Gamepad2,
  Home,
  ImagePlus,
  LayoutDashboard,
  Orbit,
  PlayCircle,
  Settings,
  X,
} from 'lucide-react';

const SIDEBAR_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'environment', label: 'Environment', icon: ImagePlus },
  { id: 'simulation', label: 'Simulation', icon: PlayCircle },
  { id: 'controls', label: 'Controls', icon: Gamepad2 },
  { id: 'comparison', label: 'Comparison', icon: Columns2, route: '/comparison' },
  { id: 'settings', label: 'Settings', icon: Settings },
];

/**
 * Responsive Simulation Dashboard sidebar navigation.
 */
export default function Sidebar({
  activeSection,
  onSelectSection,
  onNavigateRoute,
  isOpen,
  onClose,
}) {
  return (
    <>
      <div
        className={`wf-sidebar-backdrop ${isOpen ? 'is-open' : ''}`}
        onClick={onClose}
        aria-hidden="true"
      />
      <aside className={`wf-sidebar ${isOpen ? 'is-open' : ''}`} aria-label="Simulator navigation">
        <div className="wf-sidebar__top">
          <div className="wf-sidebar__brand">
            <Link to="/" className="wf-brand" onClick={onClose}>
              <span className="wf-brand__mark" aria-hidden="true">
                <Orbit size={18} />
              </span>
              <span>WorldForge</span>
            </Link>
            <button
              type="button"
              className="wf-dash-mobile-btn"
              onClick={onClose}
              aria-label="Close sidebar"
            >
              <X size={18} />
            </button>
          </div>

          <nav className="wf-sidebar__nav">
            {SIDEBAR_ITEMS.map((item) => {
              const Icon = item.icon;
              const isActive = activeSection === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  className={`wf-sidebar__item ${isActive ? 'is-active' : ''}`}
                  aria-current={isActive ? 'page' : undefined}
                  onClick={() => {
                    if (item.route && onNavigateRoute) {
                      onNavigateRoute(item.route);
                    } else {
                      onSelectSection?.(item.id);
                    }
                    onClose?.();
                  }}
                >
                  <Icon size={18} aria-hidden="true" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          <Link
            to="/"
            className="wf-sidebar__item"
            style={{ border: '1px solid var(--border-subtle)' }}
          >
            <Home size={16} aria-hidden="true" />
            <span>Back to Home</span>
          </Link>

          <div className="wf-sidebar__footer">
            <span className="wf-sidebar__footer-label">Week 1 Mode</span>
            <p className="wf-sidebar__footer-text">
              Frontend simulation demo. DiT &amp; Causal VAE inference endpoints will connect in
              upcoming milestones.
            </p>
          </div>
        </div>
      </aside>
    </>
  );
}
