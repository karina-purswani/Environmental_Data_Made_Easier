const VARIANT_STYLES = {
  connected: {
    container: 'bg-secondary/10 text-primary ring-secondary/30',
    dot: 'bg-secondary',
  },
  checking: {
    container: 'bg-warning/10 text-warning ring-warning/30',
    dot: 'bg-warning animate-pulse',
  },
  disconnected: {
    container: 'bg-danger/10 text-danger ring-danger/30',
    dot: 'bg-danger',
  },
  unknown: {
    container: 'bg-muted/10 text-muted ring-muted/30',
    dot: 'bg-muted',
  },
}

function StatusBadge({ variant = 'unknown', label }) {
  const styles = VARIANT_STYLES[variant] || VARIANT_STYLES.unknown

  return (
    <span
      role="status"
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium ring-1 ring-inset ${styles.container}`}
    >
      <span
        aria-hidden="true"
        className={`h-2 w-2 shrink-0 rounded-full ${styles.dot}`}
      />
      <span>{label}</span>
    </span>
  )
}

export default StatusBadge
