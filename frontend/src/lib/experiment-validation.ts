import {
  EXPERIMENT_STATUSES,
  type Experiment,
  type ExperimentStatus,
} from "@/types/experiment";

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function isOptionalString(
  value: unknown,
): value is string | null | undefined {
  return (
    value === undefined ||
    value === null ||
    typeof value === "string"
  );
}

function isOptionalNumber(value: unknown): value is number | null | undefined {
  return (
    value === undefined ||
    value === null ||
    (typeof value === "number" && Number.isFinite(value))
  );
}

export function isExperimentStatus(value: unknown): value is ExperimentStatus {
  return (
    typeof value === "string" &&
    EXPERIMENT_STATUSES.some((status) => status === value)
  );
}

export function isExperiment(value: unknown): value is Experiment {
  if (!isRecord(value)) {
    return false;
  }

  const hasValidRequiredFields =
    typeof value.id === "string" &&
    value.id.trim().length > 0 &&
    typeof value.name === "string" &&
    value.name.trim().length > 0 &&
    isExperimentStatus(value.status) &&
    typeof value.createdAt === "string" &&
    !Number.isNaN(Date.parse(value.createdAt));

  if (!hasValidRequiredFields) {
    return false;
  }

  return (
    isOptionalNumber(value.durationMs) &&
    isOptionalString(value.model) &&
    isOptionalString(value.dataset) &&
    isOptionalString(value.description)
  );
}

export function isExperimentArray(
  value: unknown,
): value is readonly Experiment[] {
  return Array.isArray(value) && value.every(isExperiment);
}
