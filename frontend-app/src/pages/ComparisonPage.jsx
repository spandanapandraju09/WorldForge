import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Cpu, Image as ImageIcon, RotateCcw, Sparkles, Upload } from 'lucide-react';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import Button from '../components/Button';
import { useSimulation } from '../hooks/useSimulation';
import { formatFileSize } from '../utils/storage';

/**
 * World State Comparison Page — compares the Initial Environment (light lavender card)
 * against the Future Simulated Environment (light baby blue card).
 */
export default function ComparisonPage() {
  const navigate = useNavigate();
  const { currentEnvironment, hasUploadedEnv, frameCount, lastAction, resetSimulation } =
    useSimulation();
  const [comparisonResetCount, setComparisonResetCount] = useState(0);

  const handleResetComparison = () => {
    resetSimulation();
    setComparisonResetCount((prev) => prev + 1);
  };

  return (
    <div className="wf-page-enter">
      <Navbar />

      <main className="wf-comparison-page">
        <div className="wf-container">
          <div className="wf-comparison-head">
            <div>
              <span className="wf-badge wf-badge--lavender">SIDE-BY-SIDE STATE VIEW</span>
              <h1 className="wf-comparison-head__title">World State Comparison</h1>
              <p className="wf-comparison-head__desc">
                Inspect your initial starting environment alongside the target generative world
                state rollout.
              </p>
            </div>

            <div className="wf-comparison-head__actions">
              <Button variant="secondary" size="sm" onClick={() => navigate('/dashboard')}>
                <ArrowLeft size={15} aria-hidden="true" />
                Back to Dashboard
              </Button>
              <Button variant="secondary" size="sm" onClick={() => navigate('/upload')}>
                <Upload size={15} aria-hidden="true" />
                Change Initial Image
              </Button>
              <Button variant="primary" size="sm" onClick={handleResetComparison}>
                <RotateCcw size={15} aria-hidden="true" />
                Reset Comparison
              </Button>
            </div>
          </div>

          <div className="wf-comparison-grid">
            {/* LEFT CARD: Initial Environment (Light Lavender) */}
            <section
              className="wf-compare-card wf-compare-card--lavender"
              aria-label="Initial Environment"
            >
              <div className="wf-compare-card__head">
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
                  <ImageIcon size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
                  <h2 className="wf-compare-card__title">Initial Environment</h2>
                </div>
                <span className="wf-badge wf-badge--lavender">Initial State</span>
              </div>

              <div className="wf-compare-frame">
                <img
                  src={currentEnvironment.dataUrl}
                  alt={`Initial environment: ${currentEnvironment.fileName}`}
                  className="wf-compare-frame__img"
                />
              </div>

              <div className="wf-compare-meta">
                <span>Source: {hasUploadedEnv ? currentEnvironment.fileName : 'Default Sample World'}</span>
                <span>
                  {currentEnvironment.isDefault
                    ? '1280 × 720px'
                    : `${formatFileSize(currentEnvironment.fileSize)} • ${currentEnvironment.width} × ${currentEnvironment.height}px`}
                </span>
              </div>
            </section>

            {/* RIGHT CARD: Future Simulated Environment (Light Baby Blue) */}
            <section
              className="wf-compare-card wf-compare-card--blue"
              aria-label="Future Simulated Environment"
            >
              <div className="wf-compare-card__head">
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
                  <Sparkles size={18} style={{ color: 'var(--accent-blue)' }} aria-hidden="true" />
                  <h2 className="wf-compare-card__title">Future Simulated Environment</h2>
                </div>
                <span className="wf-badge wf-badge--blue">Future State</span>
              </div>

              <div className="wf-compare-frame">
                <div className="wf-compare-placeholder">
                  <div className="wf-compare-placeholder__icon" aria-hidden="true">
                    <Cpu size={26} />
                  </div>
                  <p className="wf-compare-placeholder__text">
                    Generated world frames will appear here after AI model integration.
                  </p>
                  <p className="wf-compare-placeholder__sub">
                    Pipeline: Causal VAE → Action-Conditioned DiT → WebRTC Stream
                  </p>
                </div>
              </div>

              <div className="wf-compare-meta">
                <span>Demo Frame Counter: #{String(frameCount).padStart(4, '0')}</span>
                <span>
                  Last Action: {lastAction}
                  {comparisonResetCount > 0 ? ' • Comparison Reset' : ''}
                </span>
              </div>
            </section>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
