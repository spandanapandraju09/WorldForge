import { Terminal } from 'lucide-react';

/**
 * Timeline-style activity log with pastel status indicator dots.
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
        {entries.map((entry) => (
          <li key={entry.id} className="wf-log-item">
            <span
              className={`wf-log-item__dot wf-log-item__dot--${entry.type || 'info'}`}
              aria-hidden="true"
            />
            <span className="wf-log-item__time">{entry.timestamp}</span>
            <span className="wf-log-item__msg">{entry.message}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
