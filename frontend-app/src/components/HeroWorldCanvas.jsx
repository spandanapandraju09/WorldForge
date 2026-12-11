import { useEffect, useRef, useState } from 'react';

const DEMO_KEYS = ['W', 'A', 'S', 'D', 'E'];

const ACTION_LABELS = {
  W: 'MOVE FORWARD',
  A: 'MOVE LEFT',
  S: 'MOVE BACKWARD',
  D: 'MOVE RIGHT',
  E: 'INTERACT',
};

/**
 * Bright pastel 3D-inspired HTML5 Canvas showcase for the Landing Page hero section.
 * Uses soft lavender, pink, baby blue, and mint gradients without dark backgrounds.
 */
export default function HeroWorldCanvas() {
  const canvasRef = useRef(null);
  const [litKeyIndex, setLitKeyIndex] = useState(0);

  useEffect(() => {
    const keyTimer = setInterval(() => {
      setLitKeyIndex((prev) => (prev + 1) % DEMO_KEYS.length);
    }, 1800);
    return () => clearInterval(keyTimer);
  }, []);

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
      { x: 0.2, y: 0.28, r: 22, color: 'rgba(255, 220, 232, 0.85)', stroke: '#F4A6C1' },
      { x: 0.82, y: 0.25, r: 26, color: 'rgba(216, 245, 232, 0.85)', stroke: '#8FD9B8' },
      { x: 0.74, y: 0.42, r: 14, color: 'rgba(255, 232, 214, 0.9)', stroke: '#F2BE99' },
      { x: 0.28, y: 0.41, r: 13, color: 'rgba(220, 203, 255, 0.85)', stroke: '#B695F8' },
    ];

    const render = () => {
      const w = canvas.width;
      const h = canvas.height;
      const horizonY = h * 0.5;

      // Bright Pastel Sky Wash
      const bg = ctx.createLinearGradient(0, 0, w, h);
      bg.addColorStop(0, '#FFFBFE');
      bg.addColorStop(0.55, '#F4EEFF');
      bg.addColorStop(1, '#DCEEFF');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, w, h);

      // Soft sun-wash behind horizon
      const wash = ctx.createRadialGradient(w * 0.5, horizonY, 12, w * 0.5, horizonY, w * 0.48);
      wash.addColorStop(0, 'rgba(255, 220, 232, 0.72)');
      wash.addColorStop(0.5, 'rgba(220, 203, 255, 0.35)');
      wash.addColorStop(1, 'rgba(255, 251, 254, 0)');
      ctx.fillStyle = wash;
      ctx.fillRect(0, 0, w, h);

      // Floating pastel 3D-style orbs
      floaters.forEach((f, idx) => {
        const fx = f.x * w;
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
      floorGrad.addColorStop(0, 'rgba(243, 236, 255, 0.85)');
      floorGrad.addColorStop(1, 'rgba(220, 238, 255, 0.95)');
      ctx.fillStyle = floorGrad;
      ctx.fillRect(0, horizonY, w, h - horizonY);

      // Perspective World Grid
      const vanishX = w * 0.5 + Math.sin(t * 0.65) * 16;
      ctx.lineWidth = 1.1;

      for (let i = -8; i <= 8; i += 1) {
        ctx.strokeStyle = i === 0 ? 'rgba(124, 93, 250, 0.45)' : 'rgba(167, 139, 250, 0.32)';
        ctx.beginPath();
        ctx.moveTo(vanishX, horizonY);
        ctx.lineTo(w * 0.5 + i * (w * 0.14), h);
        ctx.stroke();
      }

      const scrollOffset = prefersReduced ? 0 : (t * 0.4) % 1;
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
      ctx.strokeStyle = 'rgba(167, 139, 250, 0.65)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, horizonY);
      ctx.lineTo(w, horizonY);
      ctx.stroke();

      // Central 3D-inspired Isometric Diamond Structure
      const centerX = vanishX;
      const centerY = horizonY - 22 + Math.sin(t * 1.8) * 4;
      const size = 34;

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

      // Right facet (Soft Pink / Blue)
      ctx.fillStyle = '#FFDCE8';
      ctx.beginPath();
      ctx.moveTo(centerX, centerY - size);
      ctx.lineTo(centerX + size * 0.85, centerY);
      ctx.lineTo(centerX, centerY + size * 0.9);
      ctx.closePath();
      ctx.fill();

      // Outline
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(centerX, centerY - size);
      ctx.lineTo(centerX + size * 0.85, centerY);
      ctx.lineTo(centerX, centerY + size * 0.9);
      ctx.lineTo(centerX - size * 0.85, centerY);
      ctx.closePath();
      ctx.stroke();

      // Subtle orbiting ring
      ctx.strokeStyle = 'rgba(124, 93, 250, 0.4)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.ellipse(centerX, centerY, 54, 18, -0.18, 0, Math.PI * 2);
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
  }, []);

  const currentKey = DEMO_KEYS[litKeyIndex];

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
          LIVE UI DEMO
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
            <span className="wf-showcase__chip" style={{ color: '#5535BE', background: 'rgba(244, 238, 255, 0.92)' }}>
              CAUSAL VAE
            </span>
          </div>
          <div className="wf-showcase__hud-row">
            <span className="wf-showcase__chip">
              ACTION: {ACTION_LABELS[currentKey]}
            </span>
            <div className="wf-showcase__keys" aria-hidden="true">
              {DEMO_KEYS.map((k, idx) => (
                <span key={k} className={`wf-showcase__key ${idx === litKeyIndex ? 'is-lit' : ''}`}>
                  {k}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
