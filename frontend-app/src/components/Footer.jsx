import { Link } from 'react-router-dom';
import { Orbit } from 'lucide-react';

/**
 * Light lavender footer displaying WorldForge identity, navigation links, and project category.
 */
export default function Footer() {
  return (
    <footer className="wf-footer">
      <div className="wf-container">
        <div className="wf-footer__grid">
          <div>
            <Link to="/" className="wf-brand" aria-label="WorldForge Home">
              <span className="wf-brand__mark" aria-hidden="true">
                <Orbit size={18} />
              </span>
              <span>WorldForge</span>
              <span className="wf-brand__tag">AI</span>
            </Link>
            <p className="wf-footer__desc">
              Action-Conditioned Generative World Model Simulator. Transforming static environments
              into interactive simulated worlds.
            </p>
          </div>

          <div className="wf-footer__meta">
            <span className="wf-footer__label">Navigation</span>
            <Link to="/">Home</Link>
            <Link to="/upload">Initialize Environment</Link>
            <Link to="/dashboard">Simulation Dashboard</Link>
            <Link to="/comparison">World State Comparison</Link>
          </div>

          <div className="wf-footer__meta">
            <span className="wf-footer__label">Project Category</span>
            <span>Generative AI / World Simulation</span>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: '0.2rem' }}>
              Action-Conditioned DiT • Causal VAE • WebRTC
            </span>
          </div>
        </div>

        <div className="wf-footer__bottom">
          <span>&copy; {new Date().getFullYear()} WorldForge Project. All rights reserved.</span>
          <span>Built with React, Vite &amp; HTML5 Canvas</span>
        </div>
      </div>
    </footer>
  );
}
