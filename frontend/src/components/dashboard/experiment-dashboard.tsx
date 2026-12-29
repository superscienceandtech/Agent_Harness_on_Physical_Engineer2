"use client";

import { useCallback, useMemo, useRef, useState } from "react";
import Link from "next/link";
import {
  DataTable,
  type DataTableColumn,
} from "@/components/dashboard/data-table";
import { ExperimentDetails } from "@/components/dashboard/experiment-details";
import { FilterPanel } from "@/components/dashboard/filter-panel";
import { MetricCard } from "@/components/dashboard/metric-card";
import { SearchInput } from "@/components/dashboard/search-input";
import { StatusBadge } from "@/components/dashboard/status-badge";
import { ExperimentStatusFigure } from "@/components/dashboard/experiment-status-figure";
import { ExperimentDurationFigure } from "@/components/dashboard/experiment-duration-figure";
import { formatExperimentDurationValue } from "@/lib/experiment-duration";
import type { DashboardDataState } from "@/lib/dashboard-state";
import { isExperimentArray } from "@/lib/experiment-validation";
import {
  EXPERIMENT_STATUSES,
  type Experiment,
  type ExperimentStatusFilter,
} from "@/types/experiment";

export interface ExperimentDashboardProps {
  dataState: DashboardDataState<unknown>;
  onRetry?: () => void;
}

type ValidatedState =
  | { kind: "loading" }
  | { kind: "error"; message: string }
  | { kind: "empty" }
  | { kind: "invalid" }
  | {
      kind: "ready";
      data: readonly Experiment[];
      notice?: string;
    };

const STATUS_OPTIONS: readonly {
  value: ExperimentStatusFilter;
  label: string;
}[] = [
  { value: "all", label: "All statuses" },
  ...EXPERIMENT_STATUSES.map((status) => ({
    value: status,
    label: status.charAt(0).toUpperCase() + status.slice(1),
  })),
];

const EMPTY_EXPERIMENTS: readonly Experiment[] = [];

function formatDate(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Unavailable"
    : date.toLocaleDateString(undefined, {
        dateStyle: "medium",
      });
}

function validateState(dataState: DashboardDataState<unknown>): ValidatedState {
  switch (dataState.status) {
    case "loading":
      return { kind: "loading" };
    case "error":
      return { kind: "error", message: dataState.userMessage };
    case "empty":
      return { kind: "empty" };
    case "partial":
      return isExperimentArray(dataState.data)
        ? {
            kind: "ready",
            data: dataState.data,
            notice: dataState.userNotice,
          }
        : { kind: "invalid" };
    case "success":
      return isExperimentArray(dataState.data)
        ? { kind: "ready", data: dataState.data }
        : { kind: "invalid" };
  }
}

function StateMessage({
  title,
  children,
  action,
}: {
  title: string;
  children: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="experiment-state" role="status">
      <strong>{title}</strong>
      <p>{children}</p>
      {action}
    </div>
  );
}

export function ExperimentDashboard({
  dataState,
  onRetry,
}: ExperimentDashboardProps) {
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] =
    useState<ExperimentStatusFilter>("all");
  const [selectedExperiment, setSelectedExperiment] =
    useState<Experiment | null>(null);
  const detailsTriggerRef = useRef<HTMLButtonElement | null>(null);
  const closeExperimentDetails = useCallback(() => {
    setSelectedExperiment(null);
  }, []);

  const validatedState = useMemo(() => validateState(dataState), [dataState]);
  const experiments =
    validatedState.kind === "ready"
      ? validatedState.data
      : EMPTY_EXPERIMENTS;

  const filteredExperiments = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase();

    return experiments.filter((experiment) => {
      const matchesQuery =
        normalizedQuery.length === 0 ||
        experiment.name.toLowerCase().includes(normalizedQuery) ||
        experiment.id.toLowerCase().includes(normalizedQuery);
      const matchesStatus =
        statusFilter === "all" || experiment.status === statusFilter;

      return matchesQuery && matchesStatus;
    });
  }, [experiments, query, statusFilter]);

  const metricValues = useMemo(
    () => ({
      total: experiments.length,
      completed: experiments.filter(
        (experiment) => experiment.status === "completed",
      ).length,
      running: experiments.filter(
        (experiment) => experiment.status === "running",
      ).length,
      failed: experiments.filter(
        (experiment) => experiment.status === "failed",
      ).length,
    }),
    [experiments],
  );

  const columns = useMemo<readonly DataTableColumn<Experiment>[]>(
    () => [
      {
        id: "id",
        header: "Experiment ID",
        accessor: (experiment) => experiment.id,
        sortable: true,
      },
      {
        id: "name",
        header: "Experiment name",
        accessor: (experiment) => experiment.name,
        sortable: true,
      },
      {
        id: "status",
        header: "Status",
        accessor: (experiment) => experiment.status,
        render: (experiment) => (
          <StatusBadge status={experiment.status} />
        ),
        sortable: true,
      },
      {
        id: "created",
        header: "Created",
        accessor: (experiment) => experiment.createdAt,
        render: (experiment) => formatDate(experiment.createdAt),
        sortable: true,
      },
      {
        id: "duration",
        header: "Duration",
        accessor: (experiment) => experiment.durationMs ?? null,
        render: (experiment) =>
          formatExperimentDurationValue(experiment.durationMs),
        sortable: true,
      },
      {
        id: "details",
        header: "Details",
        accessor: () => null,
        render: (experiment) => (
          <button
            type="button"
            className="details-button"
            onClick={(event) => {
              detailsTriggerRef.current = event.currentTarget;
              setSelectedExperiment(experiment);
            }}
            aria-label={`View details for ${experiment.id}`}
          >
            View details
          </button>
        ),
      },
    ],
    [],
  );

  function clearAll() {
    setQuery("");
    setStatusFilter("all");
  }

  if (validatedState.kind === "loading") {
    return (
      <main className="experiment-page">
        <div className="experiment-container">
          <StateMessage title="Loading experiments">
            Loading the synthetic experiment dataset.
          </StateMessage>
        </div>
      </main>
    );
  }

  if (validatedState.kind === "error") {
    return (
      <main className="experiment-page">
        <div className="experiment-container">
          <div className="experiment-state experiment-state-error" role="alert">
            <strong>Unable to load experiments</strong>
            <p>{validatedState.message}</p>
            {onRetry ? (
              <button type="button" onClick={onRetry}>
                Try again
              </button>
            ) : null}
          </div>
        </div>
      </main>
    );
  }

  if (validatedState.kind === "invalid") {
    return (
      <main className="experiment-page">
        <div className="experiment-container">
          <div className="experiment-state experiment-state-error" role="alert">
            <strong>Invalid experiment data</strong>
            <p>
              The experiment dataset is incomplete or uses an unsupported
              format.
            </p>
          </div>
        </div>
      </main>
    );
  }

  if (validatedState.kind === "empty") {
    return (
      <main className="experiment-page">
        <div className="experiment-container">
          <StateMessage title="No experiments available">
            No experiment records are available for this view.
          </StateMessage>
        </div>
      </main>
    );
  }

  return (
    <main className="experiment-page">
      <div className="experiment-container">
        <header className="experiment-header">
          <div>
            <p className="eyebrow">PLE VANGUARD / EXPERIMENTS</p>
            <h1>
              Experiment dashboard<span>.</span>
            </h1>
            <p className="intro-copy">
              Search, filter, sort, and inspect synthetic experiment records.
            </p>
          </div>
          <div className="experiment-header-actions">
            <span className="demo-label">SYNTHETIC DEMO DATA</span>
            <Link href="/">← Overview</Link>
          </div>
        </header>

        {validatedState.notice ? (
          <div className="partial-notice" role="status">
            {validatedState.notice}
          </div>
        ) : null}

        <section className="metric-grid" aria-label="Synthetic experiment summary">
          <MetricCard
            label="Demo experiments"
            value={metricValues.total}
            detail="Synthetic records"
          />
          <MetricCard
            label="Completed"
            value={metricValues.completed}
            detail="Synthetic completed status"
          />
          <MetricCard
            label="Running"
            value={metricValues.running}
            detail="Synthetic running status"
          />
          <MetricCard
            label="Failed"
            value={metricValues.failed}
            detail="Synthetic failed status"
          />
        </section>

        <ExperimentStatusFigure experiments={experiments} />
        <ExperimentDurationFigure experiments={experiments} />

        <section className="experiment-table-section" aria-labelledby="experiment-table-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">SYNTHETIC DATASET</p>
              <h2 id="experiment-table-title">Experiment listing</h2>
            </div>
            <span className="data-note">
              Not official competition results
            </span>
          </div>

          <div className="experiment-controls">
            <SearchInput
              id="experiment-search"
              label="Search experiments"
              value={query}
              placeholder="Search by name or ID"
              onChange={setQuery}
            />
            <FilterPanel
              id="experiment-status"
              label="Experiment status"
              value={statusFilter}
              options={STATUS_OPTIONS}
              clearValue="all"
              onChange={setStatusFilter}
              onClear={() => setStatusFilter("all")}
            />
            <button
              type="button"
              className="clear-all-button"
              onClick={clearAll}
              disabled={query.length === 0 && statusFilter === "all"}
            >
              Clear search and filters
            </button>
          </div>

          <DataTable
            key={`${query}-${statusFilter}`}
            columns={columns}
            data={filteredExperiments}
            getRowKey={(experiment) => experiment.id}
            pageSize={5}
            caption="Synthetic experiments with status, creation date, and duration"
            emptyTitle="No experiments match"
            emptyMessage="Try a different search or clear the selected status filter."
            emptyAction={
              <button
                type="button"
                className="clear-all-button"
                onClick={clearAll}
              >
                Clear search and filters
              </button>
            }
            tableLabel="Synthetic experiment list"
          />
        </section>
      </div>

      {selectedExperiment ? (
        <ExperimentDetails
          experiment={selectedExperiment}
          onClose={closeExperimentDetails}
          returnFocusRef={detailsTriggerRef}
        />
      ) : null}
    </main>
  );
}
