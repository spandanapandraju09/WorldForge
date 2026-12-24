import {
  ClipboardList,
  Gamepad2,
  ImagePlus,
  Layers,
  Pause,
  Play,
  RotateCcw,
  Terminal,
  Trash2,
} from 'lucide-react';
import Button from './Button';
import { useSimulation } from '../hooks/useSimulation';

const ACTIVITY_META = {
  started: {
    label: 'Simulation Started',
    icon: Play,
    tone: 'mint',
  },
  paused: {
    label: 'Simulation Paused',
    icon: Pause,
    tone: 'peach',
  },
  reset: {
    label: 'Simulation Reset',
    icon: RotateCcw,
    tone: 'lavender',
  },
  image_uploaded: {
    label: 'Image Uploaded',
    icon: ImagePlus,
    tone: 'blue',
  },
  keyboard_action: {
    label: 'Keyboard Action',
    icon: Gamepad2,
    tone: 'pink',
  },
  environment_updated: {
    label: 'Environment Updated',
    icon: Layers,
    tone: 'lavender',
  },
  // Legacy fallback mappings
  status: {
    label: 'Simulation Status',
    icon: Play,
    tone: 'mint',
  },
  action: {
    label: 'Keyboard Action',
    icon: Gamepad2,
    tone: 'pink',
  },
  system: {
    label: 'Environment Updated',
    icon: Layers,
    tone: 'lavender',
  },
  info: {
    label: 'Info',
    icon: Layers,
    tone: 'blue',
  },
};

/**
 * Pastel timeline-style Activity Log displaying simulation lifecycle, environment,
 * and keyboard actions with distinct icons, status indicators, clear control, and empty state.
 */
export default function ActivityLog({ entries: entriesProp, onClear: onClearProp }) {
  const { activityLog, clearActivityLog } = useSimulation();
  const entries = entriesProp ?? activityLog;
  const handleClear = onClearProp ?? clearActivityLog;

  return (
    <section className="wf-card wf-log-panel" aria-label="Simulation Activity Log">
      <div className="wf-panel-head">
        <div className="wf-panel-title-wrap">
          <Terminal size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
          <h2 className="wf-panel-title">Activity Log</h2>
          <span className="wf-badge wf-badge--lavender">
            {entries.length} {entries.length === 1 ? 'event' : 'events'}
          </span>
        </div>

        <Button
          variant="danger"
          size="sm"
          className="wf-log-clear-btn"
          onClick={handleClear}
          disabled={entries.length === 0}
          aria-label="Clear Activity Log"
        >
          <Trash2 size={13} aria-hidden="true" />
          Clear Activity Log
        </Button>
      </div>

      {entries.length === 0 ? (
        <div className="wf-log-empty" role="status" aria-live="polite">
          <div className="wf-log-empty__icon" aria-hidden="true">
            <ClipboardList size={22} />
          </div>
          <p className="wf-log-empty__title">No simulation activities yet</p>
          <p className="wf-log-empty__desc">
            Press Play, upload an environment image, or use W A S D E Space controls to record
            events here.
          </p>
        </div>
      ) : (
        <ul className="wf-log-list" aria-live="polite">
          {entries.map((entry) => {
            const meta = ACTIVITY_META[entry.type] || ACTIVITY_META.environment_updated;
            const Icon = meta.icon;

            return (
              <li key={entry.id} className={`wf-log-item wf-log-item--${meta.tone}`}>
                <span
                  className={`wf-log-item__dot wf-log-item__dot--${meta.tone}`}
                  aria-hidden="true"
                />

                <span className={`wf-log-item__icon wf-log-item__icon--${meta.tone}`} aria-hidden="true">
                  <Icon size={14} />
                </span>

                <div className="wf-log-item__body">
                  <div className="wf-log-item__meta">
                    <span className={`wf-log-item__tag wf-log-item__tag--${meta.tone}`}>
                      {meta.label}
                    </span>
                    <time className="wf-log-item__time" dateTime={entry.timestamp}>
                      {entry.timestamp}
                    </time>
                  </div>
                  <p className="wf-log-item__msg">{entry.message}</p>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
