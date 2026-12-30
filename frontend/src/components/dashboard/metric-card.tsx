export interface MetricCardProps {
  label: string;
  value: string | number | null | undefined;
  detail: string;
}

export function MetricCard({ label, value, detail }: MetricCardProps) {
  const isUnavailable = value === null || value === undefined || value === "";
  const displayValue = isUnavailable ? "Unavailable" : String(value);

  return (
    <article className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <span className="metric-index" aria-hidden="true">
          DATA
        </span>
      </div>
      <p
        className={`metric-value${isUnavailable ? " metric-value-unavailable" : ""}`}
        aria-label={`${label}: ${displayValue}`}
      >
        {displayValue}
      </p>
      <div className="metric-foot">
        <span className="metric-foot-dot" aria-hidden="true" />
        {detail}
        {isUnavailable ? <span className="unavailable">UNAVAILABLE</span> : null}
      </div>
    </article>
  );
}
