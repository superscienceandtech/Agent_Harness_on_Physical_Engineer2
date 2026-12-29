import type { Experiment } from "@/types/experiment";
import {
  formatExperimentDuration,
  summarizeExperimentDuration,
} from "@/lib/experiment-duration";

export interface ExperimentDurationFigureProps {
  experiments: readonly Experiment[];
}

export function ExperimentDurationFigure({
  experiments,
}: ExperimentDurationFigureProps) {
  const summaries = experiments.map((experiment) => ({
    experiment,
    summary: summarizeExperimentDuration(experiment),
  }));
  const validSummaries = summaries.filter(
    ({ summary }) => summary.classification === "valid",
  );
  const unavailableCount = summaries.filter(
    ({ summary }) => summary.classification === "unavailable",
  ).length;
  const invalidCount = summaries.filter(
    ({ summary }) => summary.classification === "invalid",
  ).length;
  const maximumDuration =
    validSummaries.length === 0
      ? 0
      : Math.max(
          ...validSummaries.map(
            ({ summary }) => summary.durationSeconds ?? 0,
          ),
        );

  return (
    <section
      className="experiment-duration-figure"
      aria-labelledby="experiment-duration-title"
    >
      <div className="duration-figure-heading">
        <div>
          <p className="eyebrow">SYNTHETIC EXPERIMENT ANALYSIS</p>
          <h2 id="experiment-duration-title">
            Synthetic experiment duration analysis
          </h2>
        </div>
        <span className="duration-figure-warning">
          SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS
        </span>
      </div>

      <div
        className="duration-figure-counts"
        aria-label="Duration counts"
      >
        <div className="duration-count duration-count-valid">
          <span>Valid</span>
          <strong aria-label={`${validSummaries.length} valid durations`}>
            {validSummaries.length}
          </strong>
        </div>
        <div className="duration-count duration-count-unavailable">
          <span>Unavailable</span>
          <strong
            aria-label={`${unavailableCount} unavailable durations`}
          >
            {unavailableCount}
          </strong>
        </div>
        <div className="duration-count duration-count-invalid">
          <span>Invalid</span>
          <strong aria-label={`${invalidCount} invalid durations`}>
            {invalidCount}
          </strong>
        </div>
      </div>

      {validSummaries.length === 0 ? (
        <div
          className="duration-figure-empty"
          role="status"
        >
          <strong>No valid experiment durations</strong>
          <p>
            There are no finite, non-negative duration values to plot.
          </p>
        </div>
      ) : (
        <ul className="duration-figure-list" aria-label="Experiment durations">
          {summaries.map(({ experiment, summary }, index) => {
            const durationSeconds = summary.durationSeconds;
            const isValid = summary.classification === "valid";
            const durationLabel = isValid
              ? formatExperimentDuration(durationSeconds ?? 0)
              : summary.classification === "unavailable"
                ? "Unavailable"
                : "Invalid";
            const barWidth =
              isValid && maximumDuration > 0
                ? ((durationSeconds ?? 0) / maximumDuration) * 100
                : 0;

            return (
              <li
                className="duration-figure-item"
                key={`${experiment.id}-${index}`}
                aria-label={`${experiment.name}, ${experiment.id}, ${durationLabel}`}
              >
                <div className="duration-figure-label">
                  <div>
                    <strong>{experiment.name}</strong>
                    <span>{experiment.id}</span>
                  </div>
                  <b>{durationLabel}</b>
                </div>
                <div className="duration-figure-track" aria-hidden="true">
                  {isValid ? (
                    <span
                      className="duration-figure-bar"
                      style={{ width: `${barWidth}%` }}
                    />
                  ) : null}
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
