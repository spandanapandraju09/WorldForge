import {
  ArrowDown,
  ArrowLeft,
  ArrowRight,
  ArrowUp,
  Gamepad2,
  Hand,
  Pause,
  Play,
} from 'lucide-react';
import { CONTROL_ACTIONS } from '../hooks/useKeyboardControls';

const ACTION_ICONS = {
  W: ArrowUp,
  A: ArrowLeft,
  S: ArrowDown,
  D: ArrowRight,
  E: Hand,
};

function getActionByKey(key) {
  return CONTROL_ACTIONS.find((a) => a.key === key);
}

/**
 * Interactive Action Control Center featuring a pastel WASD + E + Space cluster.
 * Supports physical keyboard presses, mouse clicks, and touch interactions uniformly.
 */
export default function KeyboardControls({
  pressedKey,
  pressedKeys = [],
  activeAction,
  lastAction,
  simulationStatus = 'Ready',
  onActionStart,
  onActionEnd,
}) {
  const isKeyActive = (key) => pressedKeys.includes(key) || pressedKey === key;

  const renderKeyButton = (keyName, variant = 'lavender') => {
    const action = getActionByKey(keyName);
    if (!action) return null;
    const isActive = isKeyActive(action.key);
    const Icon = ACTION_ICONS[action.key];

    return (
      <button
        key={action.key}
        type="button"
        className={`wf-key-btn wf-key-btn--${variant} ${isActive ? 'is-active' : ''}`}
        aria-label={`${action.key} — ${action.label}`}
        aria-pressed={isActive}
        onPointerDown={(e) => {
          if (e.button !== undefined && e.button !== 0 && e.pointerType === 'mouse') return;
          onActionStart(action);
        }}
        onPointerUp={() => onActionEnd(action)}
        onPointerLeave={() => {
          if (isActive) onActionEnd(action);
        }}
        onPointerCancel={() => {
          if (isActive) onActionEnd(action);
        }}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && !e.repeat) {
            e.preventDefault();
            onActionStart(action);
          }
        }}
        onKeyUp={(e) => {
          if (e.key === 'Enter') {
            e.preventDefault();
            onActionEnd(action);
          }
        }}
      >
        <div className="wf-key-btn__top">
          <span className="wf-key-btn__cap">{action.key}</span>
          {Icon && <Icon size={13} className="wf-key-btn__dir" aria-hidden="true" />}
        </div>
        <span className="wf-key-btn__label">{action.shortLabel}</span>
      </button>
    );
  };

  const spaceAction = getActionByKey('Space');
  const isSpaceActive = isKeyActive('Space');
  const isRunning = simulationStatus === 'Running';

  return (
    <section className="wf-card wf-controls-panel" aria-label="Action Control Center">
      <div className="wf-panel-head">
        <div className="wf-panel-title-wrap">
          <Gamepad2 size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
          <h2 className="wf-panel-title">Action Control Center</h2>
        </div>
        <span className="wf-badge wf-badge--lavender">WASD + E + Space</span>
      </div>

      {/* Ergonomic WASD + E + Space Key Cluster */}
      <div className="wf-keygrid">
        <div className="wf-key-spacer" aria-hidden="true">
          <span className="wf-key-spacer__tag">MOVEMENT</span>
          <span className="wf-key-spacer__hint">Hold or tap</span>
        </div>

        {renderKeyButton('W', 'lavender')}
        {renderKeyButton('E', 'pink')}

        {renderKeyButton('A', 'lavender')}
        {renderKeyButton('S', 'lavender')}
        {renderKeyButton('D', 'lavender')}

        {spaceAction && (
          <button
            type="button"
            className={`wf-key-btn wf-key-btn--wide ${isRunning ? 'wf-key-btn--mint' : 'wf-key-btn--blue'} ${
              isSpaceActive ? 'is-active' : ''
            }`}
            aria-label="Space — Pause / Resume"
            aria-pressed={isSpaceActive}
            onPointerDown={(e) => {
              if (e.button !== undefined && e.button !== 0 && e.pointerType === 'mouse') return;
              onActionStart(spaceAction);
            }}
            onPointerUp={() => onActionEnd(spaceAction)}
            onPointerLeave={() => {
              if (isSpaceActive) onActionEnd(spaceAction);
            }}
            onPointerCancel={() => {
              if (isSpaceActive) onActionEnd(spaceAction);
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.repeat) {
                e.preventDefault();
                onActionStart(spaceAction);
              }
            }}
            onKeyUp={(e) => {
              if (e.key === 'Enter') {
                e.preventDefault();
                onActionEnd(spaceAction);
              }
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <span className="wf-key-btn__cap">Space</span>
              <span className="wf-key-btn__label" style={{ fontSize: '0.82rem' }}>
                {spaceAction.label}
              </span>
            </div>
            <span className="wf-key-btn__status-icon" aria-hidden="true">
              {isRunning ? <Pause size={15} /> : <Play size={15} />}
            </span>
          </button>
        )}
      </div>

      <div className="wf-action-readouts">
        <div className="wf-action-readout">
          <span className="wf-action-readout__label">Active Input</span>
          <span
            className={`wf-action-readout__pill ${
              activeAction !== 'Idle' ? 'is-live' : ''
            }`}
          >
            {pressedKeys.length > 0 ? `[${pressedKeys.join(' + ')}] ` : ''}
            {activeAction}
          </span>
        </div>

        <div className="wf-action-readout">
          <span className="wf-action-readout__label">Latest Keyboard Action</span>
          <span className="wf-action-readout__value">{lastAction}</span>
        </div>
      </div>
    </section>
  );
}
