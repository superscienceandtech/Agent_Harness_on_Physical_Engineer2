import type { Experiment } from "@/types/experiment";

export type ExperimentDurationClassification =
  | "valid"
  | "unavailable"
  | "invalid";

export interface ExperimentDurationSummary {
  classification: ExperimentDurationClassification;
  durationSeconds: number | null;
}

export function classifyExperimentDuration(
  value: unknown,
): ExperimentDurationClassification {
  if (value === null || value === undefined) {
    return "unavailable";
  }

  if (
    typeof value === "number" &&
    Number.isFinite(value) &&
    value >= 0
  ) {
    return "valid";
  }

  return "invalid";
}

export function summarizeExperimentDuration(
  experiment: Experiment,
): ExperimentDurationSummary {
  const classification = classifyExperimentDuration(experiment.durationMs);

  if (
    classification !== "valid" ||
    typeof experiment.durationMs !== "number"
  ) {
    return {
      classification,
      durationSeconds: null,
    };
  }

  return {
    classification,
    durationSeconds: experiment.durationMs / 1000,
  };
}

export function formatExperimentDuration(value: number): string {
  return `${value.toFixed(1)}s`;
}

export function formatExperimentDurationValue(
  value: unknown,
): string {
  const classification = classifyExperimentDuration(value);

  if (classification === "unavailable") {
    return "Unavailable";
  }

  if (classification === "invalid") {
    return "Invalid";
  }

  if (typeof value !== "number") {
    return "Invalid";
  }

  return formatExperimentDuration(value / 1000);
}
