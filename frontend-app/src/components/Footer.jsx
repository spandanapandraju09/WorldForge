import { Link } from 'react-router-dom';
import { Orbit, Sparkles } from 'lucide-react';

/**
 * Light lavender startup footer displaying WorldForge identity, product links,
 * workspace links, and research category details.
 */
export default function Footer() {
  return (
    <footer className="wf-footer">
      <div className="wf-container">
        <div className="wf-footer__grid wf-footer__grid--4col">
          <div className="wf-footer__brand-col">
            <Link to="/" className="wf-brand" aria-label="WorldForge Home">
              <span className="wf-brand__mark" aria-hidden="true">
                <Orbit size={18} />
              </span>
              <span>WorldForge</span>
              <span className="wf-brand__tag">AI</span>
            </Link>
            <p className="wf-footer__desc">
              Action-Conditioned Generative World Model Simulator. Turning static visual snapshots
              into controllable, interactive world rollouts.
            </p>
            <div style={{ marginTop: '1rem' }}>
              <span className="wf-badge wf-badge--lavender">
                <Sparkles size={12} aria-hidden="true" />
                Frontend Prototype • Week 1
              </span>
            </div>
          </div>

          <div className="wf-footer__meta">
            <span className="wf-footer__label">Platform</span>
            <Link to="/">Home</Link>
            <Link to="/#features">Features</Link>
            <Link to="/#how-it-works">How It Works</Link>
            <Link to="/#about">Architecture</Link>
          </div>

          <div className="wf-footer__meta">
            <span className="wf-footer__label">Workspace</span>
            <Link to="/upload">Initialize Environment</Link>
            <Link to="/dashboard">Simulation Dashboard</Link>
            <Link to="/comparison">World State Comparison</Link>
          </div>

          <div className="wf-footer__meta">
            <span className="wf-footer__label">Research Focus</span>
            <span>Generative AI / World Simulation</span>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: '0.2rem' }}>
              Action-Conditioned DiT • Causal VAE • WebRTC
            </span>
          </div>
        </div>

        <div className="wf-footer__bottom">
          <span>&copy; {new Date().getFullYear()} WorldForge Project. All rights reserved.</span>
          <span>Designed with React, Vite &amp; HTML5 Canvas</span>
        </div>
      </div>
    </footer>
  );
}
