import {
  EXPERIMENT_STATUSES,
  type Experiment,
} from "@/types/experiment";

export interface ExperimentStatusFigureProps {
  experiments: readonly Experiment[];
}

export function ExperimentStatusFigure({
  experiments,
}: ExperimentStatusFigureProps) {
  const counts = EXPERIMENT_STATUSES.reduce(
    (statusCounts, status) => {
      statusCounts[status] = experiments.filter(
        (experiment) => experiment.status === status,
      ).length;
      return statusCounts;
    },
    {} as Record<(typeof EXPERIMENT_STATUSES)[number], number>,
  );

  const maximumCount = Math.max(
    0,
    ...EXPERIMENT_STATUSES.map((status) => counts[status]),
  );

  return (
    <section
      className="experiment-status-figure"
      aria-labelledby="experiment-status-title"
    >
      <div className="status-figure-heading">
        <div>
          <p className="eyebrow">SYNTHETIC DATA SUMMARY</p>
          <h2 id="experiment-status-title">
            Experiment status distribution
          </h2>
        </div>
        <span className="status-figure-warning">
          SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS
        </span>
      </div>

      <ul className="status-figure-list" aria-label="Status counts">
        {EXPERIMENT_STATUSES.map((status) => {
          const label = status.charAt(0).toUpperCase() + status.slice(1);
          const barWidth =
            maximumCount === 0 ? 0 : (counts[status] / maximumCount) * 100;

          return (
            <li className="status-figure-item" key={status}>
              <div className="status-figure-label">
                <span>{label}</span>
                <strong aria-label={`${counts[status]} ${label} experiments`}>
                  {counts[status]}
                </strong>
              </div>
              <div className="status-figure-track" aria-hidden="true">
                <span
                  className={`status-figure-bar status-figure-bar-${status}`}
                  style={{ width: `${barWidth}%` }}
                />
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
