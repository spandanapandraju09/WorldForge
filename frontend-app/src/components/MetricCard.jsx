/**
 * Reusable pastel telemetry metric card for the Simulation Dashboard.
 * Supports pastel variants: 'lavender' | 'pink' | 'mint' | 'blue'.
 */
export default function MetricCard({
  label,
  value,
  subtitle,
  icon: Icon,
  pastel = 'lavender',
}) {
  return (
    <article className={`wf-metric-card wf-metric-card--${pastel}`}>
      <div className="wf-metric-card__top">
        <span className="wf-metric-card__label">{label}</span>
        {Icon && (
          <span className="wf-metric-card__icon" aria-hidden="true">
            <Icon size={16} />
          </span>
        )}
      </div>
      <div className="wf-metric-card__value" title={String(value)}>
        {value}
      </div>
      {subtitle && <span className="wf-metric-card__sub">{subtitle}</span>}
    </article>
  );
}
