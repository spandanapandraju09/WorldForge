import { useEffect, useRef, useState } from 'react';

const DEMO_KEYS = ['W', 'A', 'S', 'D', 'E'];

const ACTION_CONFIG = {
  W: { label: 'MOVE FORWARD', dx: 0, dz: 1, pulse: false },
  A: { label: 'MOVE LEFT', dx: -1, dz: 0, pulse: false },
  S: { label: 'MOVE BACKWARD', dx: 0, dz: -1, pulse: false },
  D: { label: 'MOVE RIGHT', dx: 1, dz: 0, pulse: false },
  E: { label: 'INTERACT', dx: 0, dz: 0, pulse: true },
};

/**
 * Interactive pastel 3D-inspired HTML5 Canvas simulation preview for the Landing Page hero.
 * Cycles through sample actions automatically and also lets visitors click WASD+E pills.
 */
export default function HeroWorldCanvas() {
  const canvasRef = useRef(null);
  const [litKeyIndex, setLitKeyIndex] = useState(0);
  const [isManualOverride, setIsManualOverride] = useState(false);

  const currentKey = DEMO_KEYS[litKeyIndex];
  const currentConfig = ACTION_CONFIG[currentKey];

  useEffect(() => {
    if (isManualOverride) {
      const resumeTimer = setTimeout(() => setIsManualOverride(false), 4500);
      return () => clearTimeout(resumeTimer);
    }
    const keyTimer = setInterval(() => {
      setLitKeyIndex((prev) => (prev + 1) % DEMO_KEYS.length);
    }, 1800);
    return () => clearInterval(keyTimer);
  }, [isManualOverride]);

  const activeOffsetRef = useRef({ x: 0, y: 0, pulse: 0 });

  useEffect(() => {
    activeOffsetRef.current.pulse = currentConfig.pulse ? 1 : 0;
  }, [currentConfig]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;
    const ctx = canvas.getContext('2d');
    if (!ctx) return undefined;

    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let frameId = null;
    let t = 0;

    const floaters = [
      { x: 0.18, y: 0.27, r: 22, color: 'rgba(255, 220, 232, 0.88)', stroke: '#F4A6C1' },
      { x: 0.83, y: 0.24, r: 26, color: 'rgba(216, 245, 232, 0.88)', stroke: '#8FD9B8' },
      { x: 0.75, y: 0.41, r: 14, color: 'rgba(255, 232, 214, 0.92)', stroke: '#F2BE99' },
      { x: 0.27, y: 0.4, r: 13, color: 'rgba(220, 203, 255, 0.88)', stroke: '#B695F8' },
    ];

    const render = () => {
      const w = canvas.width;
      const h = canvas.height;
      const horizonY = h * 0.5;
      const cfg = ACTION_CONFIG[DEMO_KEYS[litKeyIndex]];

      // Smoothly interpolate subtle directional camera offset
      const targetX = cfg.dx * -22;
      const targetY = cfg.dz * 8;
      activeOffsetRef.current.x += (targetX - activeOffsetRef.current.x) * 0.08;
      activeOffsetRef.current.y += (targetY - activeOffsetRef.current.y) * 0.08;
      activeOffsetRef.current.pulse *= 0.95;

      // Bright Pastel Sky Wash
      const bg = ctx.createLinearGradient(0, 0, w, h);
      bg.addColorStop(0, '#FFFBFE');
      bg.addColorStop(0.55, '#F4EEFF');
      bg.addColorStop(1, '#DCEEFF');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, w, h);

      // Soft sun-wash behind horizon
      const wash = ctx.createRadialGradient(w * 0.5, horizonY, 12, w * 0.5, horizonY, w * 0.48);
      wash.addColorStop(0, 'rgba(255, 220, 232, 0.75)');
      wash.addColorStop(0.5, 'rgba(220, 203, 255, 0.36)');
      wash.addColorStop(1, 'rgba(255, 251, 254, 0)');
      ctx.fillStyle = wash;
      ctx.fillRect(0, 0, w, h);

      // Floating pastel 3D-style orbs
      floaters.forEach((f, idx) => {
        const fx = f.x * w + activeOffsetRef.current.x * (0.25 + idx * 0.08);
        const fy = f.y * h + Math.sin(t * 1.3 + idx * 1.4) * 6;
        ctx.fillStyle = f.color;
        ctx.beginPath();
        ctx.arc(fx, fy, f.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = f.stroke;
        ctx.lineWidth = 1.5;
        ctx.stroke();
      });

      // Pastel Ground Plane
      const floorGrad = ctx.createLinearGradient(0, horizonY, 0, h);
      floorGrad.addColorStop(0, 'rgba(243, 236, 255, 0.88)');
      floorGrad.addColorStop(1, 'rgba(220, 238, 255, 0.96)');
      ctx.fillStyle = floorGrad;
      ctx.fillRect(0, horizonY, w, h - horizonY);

      // Perspective World Grid
      const vanishX = w * 0.5 + activeOffsetRef.current.x + Math.sin(t * 0.6) * 8;
      ctx.lineWidth = 1.1;

      for (let i = -8; i <= 8; i += 1) {
        ctx.strokeStyle = i === 0 ? 'rgba(124, 93, 250, 0.45)' : 'rgba(167, 139, 250, 0.32)';
        ctx.beginPath();
        ctx.moveTo(vanishX, horizonY);
        ctx.lineTo(w * 0.5 + i * (w * 0.14) + activeOffsetRef.current.x * 1.8, h);
        ctx.stroke();
      }

      const directionSign = cfg.dz === -1 ? -1 : 1;
      const scrollOffset = prefersReduced ? 0 : (((t * 0.42 * directionSign) % 1) + 1) % 1;
      for (let row = 0; row < 8; row += 1) {
        const norm = (row + scrollOffset) / 8;
        const y = horizonY + Math.pow(norm, 1.75) * (h - horizonY);
        ctx.strokeStyle = `rgba(79, 156, 249, ${0.18 + norm * 0.25})`;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }

      // Horizon Line
      ctx.strokeStyle = 'rgba(167, 139, 250, 0.68)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, horizonY);
      ctx.lineTo(w, horizonY);
      ctx.stroke();

      // Central 3D-inspired Isometric Diamond Structure
      const centerX = vanishX;
      const centerY = horizonY - 22 + Math.sin(t * 1.8) * 4 + activeOffsetRef.current.y * 0.35;
      const size = 34 + activeOffsetRef.current.y * 0.4;

      // Shadow ellipse on floor
      ctx.fillStyle = 'rgba(124, 93, 250, 0.16)';
      ctx.beginPath();
      ctx.ellipse(centerX, horizonY + 14, 34, 8, 0, 0, Math.PI * 2);
      ctx.fill();

      // Left facet (Lavender)
      ctx.fillStyle = '#DCCBFF';
      ctx.beginPath();
      ctx.moveTo(centerX, centerY - size);
      ctx.lineTo(centerX - size * 0.85, centerY);
      ctx.lineTo(centerX, centerY + size * 0.9);
      ctx.closePath();
      ctx.fill();

      // Right facet (Soft Pink)
      ctx.fillStyle = '#FFDCE8';
      ctx.beginPath();
      ctx.moveTo(centerX, centerY - size);
      ctx.lineTo(centerX + size * 0.85, centerY);
      ctx.lineTo(centerX, centerY + size * 0.9);
      ctx.closePath();
      ctx.fill();

      // Crisp Outline
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(centerX, centerY - size);
      ctx.lineTo(centerX + size * 0.85, centerY);
      ctx.lineTo(centerX, centerY + size * 0.9);
      ctx.lineTo(centerX - size * 0.85, centerY);
      ctx.closePath();
      ctx.stroke();

      // Orbiting Trajectory Ring (+ Interaction Ripple)
      const ringScale = 1 + activeOffsetRef.current.pulse * 0.28;
      ctx.strokeStyle =
        activeOffsetRef.current.pulse > 0.15
          ? 'rgba(236, 111, 169, 0.72)'
          : 'rgba(124, 93, 250, 0.42)';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.ellipse(centerX, centerY, 54 * ringScale, 18 * ringScale, -0.18, 0, Math.PI * 2);
      ctx.stroke();

      if (!prefersReduced) {
        t += 0.025;
        frameId = requestAnimationFrame(render);
      }
    };

    render();
    return () => {
      if (frameId) cancelAnimationFrame(frameId);
    };
  }, [litKeyIndex]);

  return (
    <div className="wf-showcase">
      <div className="wf-showcase__topbar">
        <div className="wf-showcase__dots" aria-hidden="true">
          <span />
          <span />
          <span />
        </div>
        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.73rem', color: 'var(--text-secondary)' }}>
          worldforge://simulation-preview
        </span>
        <span className="wf-badge wf-badge--lavender" style={{ padding: '0.2rem 0.6rem', fontSize: '0.67rem' }}>
          FRONTEND DEMO
        </span>
      </div>

      <div className="wf-showcase__canvas-wrap">
        <canvas
          ref={canvasRef}
          width={680}
          height={425}
          className="wf-showcase__canvas"
          aria-label="Pastel 3D-inspired interactive world simulation preview"
        />
        <div className="wf-showcase__hud">
          <div className="wf-showcase__hud-row">
            <span className="wf-showcase__chip">ARCH: ACTION-CONDITIONED DiT</span>
            <span className="wf-showcase__chip" style={{ color: '#5535BE', background: 'rgba(244, 238, 255, 0.94)' }}>
              STATE ROLLOUT PREVIEW
            </span>
          </div>
          <div className="wf-showcase__hud-row">
            <span className="wf-showcase__chip">
              ACTION: {currentConfig.label}
            </span>
            <div className="wf-showcase__keys" role="group" aria-label="Interactive action preview buttons">
              {DEMO_KEYS.map((k, idx) => (
                <button
                  key={k}
                  type="button"
                  className={`wf-showcase__key ${idx === litKeyIndex ? 'is-lit' : ''}`}
                  style={{ pointerEvents: 'auto', cursor: 'pointer' }}
                  title={`Preview ${ACTION_CONFIG[k].label}`}
                  onClick={() => {
                    setLitKeyIndex(idx);
                    setIsManualOverride(true);
                  }}
                >
                  {k}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Subtle Trajectory Rollout Footer Bar */}
      <div className="wf-showcase__timeline">
        <span className="wf-showcase__timeline-label">Rollout Horizon</span>
        <div className="wf-showcase__timeline-track" aria-hidden="true">
          <span className="wf-showcase__timeline-node is-done">t₀ Input</span>
          <span className="wf-showcase__timeline-line" />
          <span className="wf-showcase__timeline-node is-active">Action: {currentKey}</span>
          <span className="wf-showcase__timeline-line" />
          <span className="wf-showcase__timeline-node">t₊₁ Next Frame</span>
        </div>
      </div>
    </div>
  );
}
