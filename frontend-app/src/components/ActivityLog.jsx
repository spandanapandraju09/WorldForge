import { Terminal } from 'lucide-react';

const TYPE_LABELS = {
  action: 'ACTION',
  status: 'STATUS',
  system: 'SYSTEM',
  info: 'INFO',
};

/**
 * Timeline-style activity log with timestamps, action type badges, and pastel status dots.
 */
export default function ActivityLog({ entries }) {
  return (
    <section className="wf-card wf-log-panel" aria-label="Simulation Activity Log">
      <div className="wf-panel-head">
        <div className="wf-panel-title-wrap">
          <Terminal size={18} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
          <h2 className="wf-panel-title">Activity Log</h2>
        </div>
        <span className="wf-badge wf-badge--lavender">{entries.length} events</span>
      </div>

      <ul className="wf-log-list" aria-live="polite">
        {entries.map((entry) => {
          const entryType = entry.type || 'info';
          const typeLabel = TYPE_LABELS[entryType] || 'INFO';

          return (
            <li key={entry.id} className="wf-log-item">
              <span
                className={`wf-log-item__dot wf-log-item__dot--${entryType}`}
                aria-hidden="true"
              />
              <span className="wf-log-item__time">{entry.timestamp}</span>
              <span className={`wf-log-item__tag wf-log-item__tag--${entryType}`}>
                {typeLabel}
              </span>
              <span className="wf-log-item__msg">{entry.message}</span>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
