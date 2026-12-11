import { Gamepad2 } from 'lucide-react';
import { CONTROL_ACTIONS } from '../hooks/useKeyboardControls';

/**
 * Interactive Action Control Center supporting both physical keyboard keys and mouse clicks.
 */
export default function KeyboardControls({
  pressedKey,
  activeAction,
  lastAction,
  onActionStart,
  onActionEnd,
}) {
  const movementKeys = CONTROL_ACTIONS.filter((a) => a.key !== 'Space');
  const spaceAction = CONTROL_ACTIONS.find((a) => a.key === 'Space');

  return (
    <section className="wf-card wf-controls-panel" aria-label="Action Control Center">
      <div className="wf-panel-head">
        <div className="wf-panel-title-wrap">
          <Gamepad2 size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
          <h2 className="wf-panel-title">Action Control Center</h2>
        </div>
        <span className="wf-badge wf-badge--lavender">WASD + E + Space</span>
      </div>

      <div className="wf-keygrid">
        {movementKeys.map((action) => {
          const isActive = pressedKey === action.key;
          return (
            <button
              key={action.key}
              type="button"
              className={`wf-key-btn ${isActive ? 'is-active' : ''}`}
              aria-label={`${action.key} — ${action.label}`}
              aria-pressed={isActive}
              onMouseDown={() => onActionStart(action)}
              onMouseUp={() => onActionEnd(action)}
              onMouseLeave={() => {
                if (isActive) onActionEnd(action);
              }}
              onTouchStart={(e) => {
                e.preventDefault();
                onActionStart(action);
              }}
              onTouchEnd={() => onActionEnd(action)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') onActionStart(action);
              }}
              onKeyUp={(e) => {
                if (e.key === 'Enter') onActionEnd(action);
              }}
            >
              <span className="wf-key-btn__cap">{action.key}</span>
              <span className="wf-key-btn__label">{action.label}</span>
            </button>
          );
        })}

        {spaceAction && (
          <button
            type="button"
            className={`wf-key-btn wf-key-btn--wide ${pressedKey === 'Space' ? 'is-active' : ''}`}
            aria-label="Space — Pause / Resume"
            aria-pressed={pressedKey === 'Space'}
            onMouseDown={() => onActionStart(spaceAction)}
            onMouseUp={() => onActionEnd(spaceAction)}
            onMouseLeave={() => {
              if (pressedKey === 'Space') onActionEnd(spaceAction);
            }}
          >
            <span className="wf-key-btn__cap">Space</span>
            <span className="wf-key-btn__label" style={{ fontSize: '0.82rem' }}>
              {spaceAction.label}
            </span>
          </button>
        )}
      </div>

      <div className="wf-action-readout">
        <span className="wf-action-readout__label">Current Action</span>
        <span className="wf-action-readout__value">{activeAction}</span>
      </div>

      <div className="wf-action-readout">
        <span className="wf-action-readout__label">Most Recent Command</span>
        <span className="wf-action-readout__value" style={{ color: 'var(--text-primary)' }}>
          {lastAction}
        </span>
      </div>
    </section>
  );
}
