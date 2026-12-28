interface StatusBadgeProps {
  state: string;
  label?: string;
}

function StatusBadge({ state, label }: StatusBadgeProps) {
  const className = state.toLowerCase().replace(/[^a-z0-9]+/g, "-");

  return (
    <span className={`status-badge status-${className}`} role="status">
      {label ?? state.replaceAll("_", " ")}
    </span>
  );
}

export default StatusBadge;
