/**
 * Reusable accessible button component following the WorldForge design system.
 */
export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  type = 'button',
  className = '',
  disabled = false,
  ...props
}) {
  const classes = [
    'wf-btn',
    `wf-btn--${variant}`,
    size !== 'md' ? `wf-btn--${size}` : '',
    className,
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <button type={type} className={classes} disabled={disabled} {...props}>
      {children}
    </button>
  );
}
