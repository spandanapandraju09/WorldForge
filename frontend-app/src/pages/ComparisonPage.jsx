import { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Activity,
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  ChevronsLeftRight,
  Columns2,
  Cpu,
  Film,
  Image as ImageIcon,
  ImageOff,
  Maximize2,
  RotateCcw,
  SlidersHorizontal,
  Sparkles,
  Upload,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import Button from '../components/Button';
import { useSimulation } from '../hooks/useSimulation';
import { formatFileSize } from '../utils/storage';

/**
 * World State Comparison Page — compares the Original Environment against the
 * Generated Environment in Side-by-Side or interactive Slider mode, with frame
 * navigation, environment metadata, and graceful empty states.
 */
export default function ComparisonPage() {
  const navigate = useNavigate();
  const {
    currentEnvironment,
    hasUploadedEnv,
    status,
    frameCount,
    lastAction,
    resetSimulation,
  } = useSimulation();

  const [viewMode, setViewMode] = useState('side-by-side'); // 'side-by-side' | 'slider'
  const [sliderPosition, setSliderPosition] = useState(50);
  const [selectedFrame, setSelectedFrame] = useState(() => frameCount);
  const [failedSrc, setFailedSrc] = useState(null);
  const [isDraggingSlider, setIsDraggingSlider] = useState(false);

  const sliderStageRef = useRef(null);

  const activeFrame = Math.min(selectedFrame, frameCount);
  const hasOriginalImage = Boolean(currentEnvironment?.dataUrl) && failedSrc !== currentEnvironment.dataUrl;

  const environmentName = hasUploadedEnv
    ? currentEnvironment.fileName
    : 'Sample Atrium World';

  const resolutionLabel =
    currentEnvironment?.width && currentEnvironment?.height
      ? `${currentEnvironment.width} × ${currentEnvironment.height} px`
      : 'Unavailable';

  const statusBadgeClass =
    status === 'Running'
      ? 'wf-badge wf-badge--running'
      : status === 'Paused'
        ? 'wf-badge wf-badge--paused'
        : 'wf-badge wf-badge--lavender';

  const handleResetComparison = () => {
    resetSimulation();
    setSelectedFrame(0);
    setSliderPosition(50);
  };

  const handlePrevFrame = () => {
    setSelectedFrame((prev) => Math.max(0, Math.min(prev, frameCount) - 1));
  };

  const handleNextFrame = () => {
    setSelectedFrame((prev) => Math.min(frameCount, Math.min(prev, frameCount) + 1));
  };

  const updateSliderFromClientX = (clientX) => {
    const stage = sliderStageRef.current;
    if (!stage) return;
    const rect = stage.getBoundingClientRect();
    if (rect.width <= 0) return;
    const pct = ((clientX - rect.left) / rect.width) * 100;
    const clamped = Math.round(Math.max(0, Math.min(100, pct)));
    setSliderPosition(clamped);
  };

  const renderOriginalMedia = () => {
    if (!hasOriginalImage) {
      return (
        <div className="wf-compare-empty" role="status">
          <div className="wf-compare-empty__icon" aria-hidden="true">
            <ImageOff size={26} />
          </div>
          <p className="wf-compare-empty__title">Original environment image unavailable</p>
          <p className="wf-compare-empty__desc">
            Upload a PNG, JPG, JPEG, or WEBP image to preview your starting world state.
          </p>
          <Button variant="primary" size="sm" onClick={() => navigate('/upload')}>
            <Upload size={14} aria-hidden="true" />
            Upload Environment
          </Button>
        </div>
      );
    }

    return (
      <img
        key={currentEnvironment.dataUrl}
        src={currentEnvironment.dataUrl}
        alt={`Original environment: ${environmentName}`}
        className="wf-compare-frame__img"
        onError={() => setFailedSrc(currentEnvironment.dataUrl)}
      />
    );
  };

  const renderGeneratedEmptyState = () => (
    <div className="wf-compare-placeholder">
      <div className="wf-compare-placeholder__icon" aria-hidden="true">
        <Cpu size={26} />
      </div>
      <p className="wf-compare-placeholder__text">
        No generated frames available yet
      </p>
      <p className="wf-compare-placeholder__desc">
        Generated world frames will appear here after AI model integration. Current demo frame
        selection is #{String(activeFrame).padStart(4, '0')}.
      </p>
      <span className="wf-compare-placeholder__sub">
        Pipeline: Causal VAE → Action-Conditioned DiT → WebRTC Stream
      </span>
    </div>
  );

  return (
    <div className="wf-page-enter">
      <Navbar />

      <main className="wf-comparison-page">
        <div className="wf-container">
          {/* Header Row */}
          <div className="wf-comparison-head">
            <div>
              <span className="wf-badge wf-badge--lavender">WORLD STATE INSPECTION</span>
              <h1 className="wf-comparison-head__title">World State Comparison</h1>
              <p className="wf-comparison-head__desc">
                Compare your Original Environment against the target Generated Environment across
                recorded simulation frames.
              </p>
            </div>

            <div className="wf-comparison-head__actions">
              <Button variant="secondary" size="sm" onClick={() => navigate('/dashboard')}>
                <ArrowLeft size={15} aria-hidden="true" />
                Back to Dashboard
              </Button>
              <Button variant="secondary" size="sm" onClick={() => navigate('/upload')}>
                <Upload size={15} aria-hidden="true" />
                Change Image
              </Button>
              <Button variant="primary" size="sm" onClick={handleResetComparison}>
                <RotateCcw size={15} aria-hidden="true" />
                Reset Comparison
              </Button>
            </div>
          </div>

          {/* 4-Card Pastel Metadata Summary Strip */}
          <section className="wf-compare-stats" aria-label="Environment and simulation details">
            <article className="wf-compare-stat wf-compare-stat--lavender">
              <div className="wf-compare-stat__top">
                <span className="wf-compare-stat__label">Environment Name</span>
                <ImageIcon size={15} className="wf-compare-stat__icon" aria-hidden="true" />
              </div>
              <div className="wf-compare-stat__value" title={environmentName}>
                {environmentName}
              </div>
            </article>

            <article className="wf-compare-stat wf-compare-stat--blue">
              <div className="wf-compare-stat__top">
                <span className="wf-compare-stat__label">Image Resolution</span>
                <Maximize2 size={15} className="wf-compare-stat__icon" aria-hidden="true" />
              </div>
              <div className="wf-compare-stat__value">{resolutionLabel}</div>
            </article>

            <article className="wf-compare-stat wf-compare-stat--pink">
              <div className="wf-compare-stat__top">
                <span className="wf-compare-stat__label">Frame Number</span>
                <Film size={15} className="wf-compare-stat__icon" aria-hidden="true" />
              </div>
              <div className="wf-compare-stat__value">
                #{String(activeFrame).padStart(4, '0')}
                <span className="wf-compare-stat__sub"> / #{String(frameCount).padStart(4, '0')}</span>
              </div>
            </article>

            <article className="wf-compare-stat wf-compare-stat--mint">
              <div className="wf-compare-stat__top">
                <span className="wf-compare-stat__label">Simulation Status</span>
                <Activity size={15} className="wf-compare-stat__icon" aria-hidden="true" />
              </div>
              <div className="wf-compare-stat__value">
                <span className={statusBadgeClass}>
                  <span className={`wf-dot ${status === 'Running' ? 'wf-dot--pulse' : ''}`} />
                  {status}
                </span>
              </div>
            </article>
          </section>

          {/* Sample Environment Hint when no custom image uploaded */}
          {!hasUploadedEnv && (
            <div className="wf-compare-notice" role="status">
              <span>
                <strong>No custom environment uploaded yet:</strong> Displaying the built-in sample
                world as the Original Environment.
              </span>
              <Button variant="secondary" size="sm" onClick={() => navigate('/upload')}>
                <Upload size={14} aria-hidden="true" />
                Upload Environment
              </Button>
            </div>
          )}

          {/* Toolbar: View Mode Toggle + Frame Navigation */}
          <section className="wf-card wf-compare-toolbar" aria-label="Comparison view and frame controls">
            <div className="wf-view-switch" role="group" aria-label="Comparison view mode">
              <button
                type="button"
                className={`wf-view-switch__btn ${viewMode === 'side-by-side' ? 'is-active' : ''}`}
                onClick={() => setViewMode('side-by-side')}
                aria-pressed={viewMode === 'side-by-side'}
              >
                <Columns2 size={15} aria-hidden="true" />
                Side-by-Side
              </button>
              <button
                type="button"
                className={`wf-view-switch__btn ${viewMode === 'slider' ? 'is-active' : ''}`}
                onClick={() => setViewMode('slider')}
                aria-pressed={viewMode === 'slider'}
              >
                <SlidersHorizontal size={15} aria-hidden="true" />
                Comparison Slider
              </button>
            </div>

            <div className="wf-frame-nav" role="group" aria-label="Frame navigation">
              <Button
                variant="secondary"
                size="sm"
                onClick={handlePrevFrame}
                disabled={activeFrame <= 0}
                aria-label="Previous Frame"
              >
                <ChevronLeft size={15} aria-hidden="true" />
                Previous Frame
              </Button>

              <div className="wf-frame-nav__indicator" aria-live="polite">
                <span>Frame</span>
                <strong>#{String(activeFrame).padStart(4, '0')}</strong>
                <span className="wf-frame-nav__total">of #{String(frameCount).padStart(4, '0')}</span>
              </div>

              <Button
                variant="secondary"
                size="sm"
                onClick={handleNextFrame}
                disabled={activeFrame >= frameCount}
                aria-label="Next Frame"
              >
                Next Frame
                <ChevronRight size={15} aria-hidden="true" />
              </Button>
            </div>
          </section>

          {/* Main Comparison Surface */}
          {viewMode === 'side-by-side' ? (
            <div className="wf-comparison-grid">
              {/* LEFT CARD: Original Environment */}
              <section
                className="wf-compare-card wf-compare-card--lavender"
                aria-label="Original Environment"
              >
                <div className="wf-compare-card__head">
                  <div className="wf-compare-card__title-wrap">
                    <ImageIcon size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
                    <h2 className="wf-compare-card__title">Original Environment</h2>
                  </div>
                  <span className="wf-badge wf-badge--lavender">Original State</span>
                </div>

                <div className="wf-compare-frame">{renderOriginalMedia()}</div>

                <div className="wf-compare-meta">
                  <span>{environmentName}</span>
                  <span>
                    {currentEnvironment?.isDefault
                      ? resolutionLabel
                      : `${formatFileSize(currentEnvironment?.fileSize || 0)} • ${resolutionLabel}`}
                  </span>
                </div>
              </section>

              {/* RIGHT CARD: Generated Environment */}
              <section
                className="wf-compare-card wf-compare-card--blue"
                aria-label="Generated Environment"
              >
                <div className="wf-compare-card__head">
                  <div className="wf-compare-card__title-wrap">
                    <Sparkles size={18} style={{ color: 'var(--accent-blue)' }} aria-hidden="true" />
                    <h2 className="wf-compare-card__title">Generated Environment</h2>
                  </div>
                  <span className="wf-badge wf-badge--blue">
                    Frame #{String(activeFrame).padStart(4, '0')}
                  </span>
                </div>

                <div className="wf-compare-frame">{renderGeneratedEmptyState()}</div>

                <div className="wf-compare-meta">
                  <span>Status: {status}</span>
                  <span>Last Action: {lastAction}</span>
                </div>
              </section>
            </div>
          ) : (
            <section
              className="wf-card wf-slider-card"
              aria-label="Interactive Image Comparison Slider"
            >
              <div className="wf-compare-card__head">
                <div className="wf-compare-card__title-wrap">
                  <SlidersHorizontal size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
                  <h2 className="wf-compare-card__title">
                    Original vs. Generated Environment Slider
                  </h2>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <span className="wf-badge wf-badge--lavender">Split: {sliderPosition}%</span>
                  <Button variant="ghost" size="sm" onClick={() => setSliderPosition(50)}>
                    Center (50%)
                  </Button>
                </div>
              </div>

              <div
                ref={sliderStageRef}
                className={`wf-slider-stage ${isDraggingSlider ? 'is-dragging' : ''}`}
                onPointerDown={(e) => {
                  setIsDraggingSlider(true);
                  e.currentTarget.setPointerCapture?.(e.pointerId);
                  updateSliderFromClientX(e.clientX);
                }}
                onPointerMove={(e) => {
                  if (!isDraggingSlider) return;
                  updateSliderFromClientX(e.clientX);
                }}
                onPointerUp={() => setIsDraggingSlider(false)}
                onPointerCancel={() => setIsDraggingSlider(false)}
              >
                {/* Base Layer (Right): Generated Environment */}
                <div className="wf-slider-layer wf-slider-layer--generated">
                  {renderGeneratedEmptyState()}
                </div>

                {/* Clipped Layer (Left): Original Environment */}
                <div
                  className="wf-slider-layer wf-slider-layer--original"
                  style={{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }}
                >
                  {renderOriginalMedia()}
                </div>

                {/* Corner Labels */}
                <span className="wf-slider-label wf-slider-label--left">
                  Original Environment
                </span>
                <span className="wf-slider-label wf-slider-label--right">
                  Generated Environment • #{String(activeFrame).padStart(4, '0')}
                </span>

                {/* Divider Line & Handle */}
                <div
                  className="wf-slider-divider"
                  style={{ left: `${sliderPosition}%` }}
                  aria-hidden="true"
                >
                  <div className="wf-slider-handle">
                    <ChevronsLeftRight size={16} />
                  </div>
                </div>
              </div>

              {/* Accessible Range Scrubber */}
              <div className="wf-slider-scrubber">
                <label htmlFor="wf-compare-range" className="wf-slider-scrubber__label">
                  Original ({sliderPosition}%)
                </label>
                <input
                  id="wf-compare-range"
                  type="range"
                  min={0}
                  max={100}
                  value={sliderPosition}
                  onChange={(e) => setSliderPosition(Number(e.target.value))}
                  className="wf-slider-range"
                  aria-label="Adjust comparison split between Original Environment and Generated Environment"
                />
                <span className="wf-slider-scrubber__label">
                  Generated ({100 - sliderPosition}%)
                </span>
              </div>
            </section>
          )}
        </div>
      </main>

      <Footer />
    </div>
  );
}
