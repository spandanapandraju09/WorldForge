import { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { Maximize2, Minimize2, MonitorPlay, PauseCircle, Upload } from 'lucide-react';
import { formatSimTime } from '../utils/storage';

/**
 * Live World Preview white card with pastel blue frame, running/paused visual feedback,
 * HTML5 Canvas spatial HUD, and clear frontend simulation demo labels.
 */
export default function EnvironmentPreview({
  environment,
  hasUploadedEnv,
  status,
  frameCount,
  simTimeSeconds,
  activeAction,
  actionOffset,
  showHudOverlay = true,
  enableMotionPreview = true,
  isExpanded = false,
  onToggleExpand,
  children,
}) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    ctx.clearRect(0, 0, width, height);

    if (!showHudOverlay) return;

    // Soft pastel corner framing guides
    ctx.strokeStyle =
      status === 'Running' ? 'rgba(22, 156, 107, 0.55)' : 'rgba(124, 93, 250, 0.52)';
    ctx.lineWidth = 2;
    const pad = 22;
    const arm = 18;

    const corners = [
      [pad, pad, 1, 1],
      [width - pad, pad, -1, 1],
      [pad, height - pad, 1, -1],
      [width - pad, height - pad, -1, -1],
    ];
    corners.forEach(([cx, cy, dx, dy]) => {
      ctx.beginPath();
      ctx.moveTo(cx + dx * arm, cy);
      ctx.lineTo(cx, cy);
      ctx.lineTo(cx, cy + dy * arm);
      ctx.stroke();
    });

    // Center spatial reticle
    const centerX = width / 2 + (enableMotionPreview ? actionOffset.x * 0.6 : 0);
    const centerY = height / 2;
    ctx.strokeStyle = status === 'Running' ? 'rgba(124, 93, 250, 0.62)' : 'rgba(119, 115, 140, 0.45)';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.arc(centerX, centerY, 20, 0, Math.PI * 2);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(centerX - 28, centerY);
    ctx.lineTo(centerX - 10, centerY);
    ctx.moveTo(centerX + 10, centerY);
    ctx.lineTo(centerX + 28, centerY);
    ctx.moveTo(centerX, centerY - 28);
    ctx.lineTo(centerX, centerY - 10);
    ctx.moveTo(centerX, centerY + 10);
    ctx.lineTo(centerX, centerY + 28);
    ctx.stroke();

    // Directional vector indicator when an action is active
    if (activeAction && activeAction !== 'Idle') {
      let vx = 0;
      let vy = 0;
      if (activeAction.includes('Forward')) vy = -44;
      if (activeAction.includes('Backward')) vy = 44;
      if (activeAction.includes('Left')) vx = -44;
      if (activeAction.includes('Right')) vx = 44;

      if (vx !== 0 || vy !== 0) {
        ctx.strokeStyle = '#7C5DFA';
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.lineTo(centerX + vx, centerY + vy);
        ctx.stroke();

        ctx.fillStyle = '#EC6FA9';
        ctx.beginPath();
        ctx.arc(centerX + vx, centerY + vy, 4.5, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }, [showHudOverlay, enableMotionPreview, actionOffset, status, activeAction, frameCount]);

  const badgeClass =
    status === 'Running'
      ? 'wf-badge wf-badge--running'
      : status === 'Paused'
        ? 'wf-badge wf-badge--paused'
        : 'wf-badge wf-badge--lavender';

  const stateClass =
    status === 'Running' ? 'is-running' : status === 'Paused' ? 'is-paused' : 'is-ready';

  const transformStyle = enableMotionPreview
    ? {
        transform: `translate3d(${actionOffset.x}px, ${actionOffset.y}px, 0) scale(${actionOffset.zoom})`,
      }
    : undefined;

  return (
    <section
      className={`wf-card wf-preview-panel ${stateClass}`}
      aria-label="Live World Preview"
    >
      <div className="wf-panel-head">
        <div className="wf-panel-title-wrap">
          <MonitorPlay size={19} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
          <h2 className="wf-panel-title">Live World Preview</h2>
        </div>

        <div className="wf-preview-panel__badges">
          <span className="wf-badge wf-badge--blue">Frontend Simulation Demo</span>
          <span className={badgeClass}>
            <span className={`wf-dot ${status === 'Running' ? 'wf-dot--pulse' : ''}`} />
            {status}
          </span>
          {onToggleExpand && (
            <button
              type="button"
              className="wf-icon-toggle"
              onClick={onToggleExpand}
              aria-label={isExpanded ? 'Restore split layout' : 'Expand preview workspace'}
              title={isExpanded ? 'Split view' : 'Wide preview'}
            >
              {isExpanded ? <Minimize2 size={15} /> : <Maximize2 size={15} />}
            </button>
          )}
        </div>
      </div>

      {!hasUploadedEnv && (
        <div className="wf-alert wf-alert--info" style={{ marginTop: 0 }}>
          <Upload size={16} aria-hidden="true" />
          <span>
            Showing default pastel sample environment.{' '}
            <Link to="/upload" style={{ color: '#4c2db8', textDecoration: 'underline', fontWeight: 700 }}>
              Upload a custom environment image
            </Link>{' '}
            to initialize your own starting world.
          </span>
        </div>
      )}

      <div className={`wf-viewport-backdrop ${stateClass}`}>
        <div className={`wf-viewport ${isExpanded ? 'is-expanded' : ''}`}>
          <div className="wf-viewport__media" style={transformStyle}>
            <img
              src={environment.dataUrl}
              alt={`WorldForge environment preview (${environment.fileName})`}
              className="wf-viewport__img"
            />
          </div>

          <canvas
            ref={canvasRef}
            width={960}
            height={540}
            className="wf-viewport__canvas"
            aria-hidden="true"
          />

          {actionOffset.pulse && <div className="wf-viewport__pulse" aria-hidden="true" />}

          {status === 'Paused' && (
            <div className="wf-viewport__paused-banner" aria-live="polite">
              <PauseCircle size={16} aria-hidden="true" />
              <span>Simulation Paused • Press Play or Space to resume</span>
            </div>
          )}

          <div className="wf-viewport__overlay-top">
            <span className="wf-hud-chip wf-hud-chip--demo">
              FRONTEND DEMO • NO AI MODEL CONNECTED
            </span>
            <span className="wf-hud-chip">
              FRAME {String(frameCount).padStart(4, '0')}
            </span>
          </div>

          <div className="wf-viewport__overlay-bottom">
            <span className="wf-hud-chip">
              ACTION: {activeAction.toUpperCase()}
            </span>
            <span className="wf-hud-chip">
              TIME {formatSimTime(simTimeSeconds)} • {environment.fileName}
            </span>
          </div>
        </div>
      </div>

      <div className="wf-sim-progress" aria-hidden="true">
        <div className={`wf-sim-progress__bar ${status === 'Running' ? 'is-running' : ''}`} />
      </div>

      {children}
    </section>
  );
}
