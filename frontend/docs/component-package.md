# PLE Vanguard Frontend Component Package

## Package boundary

Reusable exports are available from `src/components/index.ts`. Components are presentation-first and use local React state or explicitly supplied props. The package does not provide API integration or runtime data loading.

```tsx
import {
  ExperimentDashboard,
  MetricCard,
  type Experiment,
  type DashboardDataState,
} from "@/components";
```

## Synthetic-only data

The Experiment Dashboard is backed by `src/data/demo-experiments.ts`. Its records are synthetic and must not be presented as official competition results or operational metrics. Every synthetic view preserves:

`SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS`

The existing `isExperimentArray` validation boundary rejects unsupported duration types before the figure receives data. It also rejects NaN and Infinity. Finite negative numbers pass this boundary and are classified as invalid by the duration components.

## Dashboard components

### `ExperimentDashboard`

- Purpose: compose the synthetic experiment summary, status figure, duration figure, search/filter controls, sortable table, pagination, and details dialog.
- Props: `dataState: DashboardDataState<unknown>` and optional `onRetry`.
- Data: a validated array of `Experiment` records.
- Synthetic limitation: only demo fixture data is supported. Unsupported data sets render the existing invalid-data state.
- Usage:

```tsx
<ExperimentDashboard
  dataState={{ status: "success", data: demoExperiments }}
/>
```

### `ExperimentStatusFigure`

- Purpose: display synthetic experiment status counts and horizontal proportional bars.
- Props: `experiments: readonly Experiment[]`.
- Accessibility: the bar graphics are decorative; counts use accessible labels.

### `ExperimentDurationFigure`

- Purpose: classify and display synthetic experiment durations.
- Props: `experiments: readonly Experiment[]`.
- Duration rules: finite non-negative numbers are valid, including zero; `null`, `undefined`, and missing values are unavailable; negative, NaN, Infinity, strings, booleans, objects, and arrays are invalid.
- Presentation: milliseconds are converted to seconds with one decimal place. Valid bars are proportional to the maximum valid duration.
- Boundary limitation: invalid runtime types are normally stopped by `isExperimentArray`, so they do not reach the component as individual rows.

### `ExperimentDetails`

- Purpose: show a keyboard-contained experiment detail dialog.
- Props: `experiment`, `onClose`, and `returnFocusRef`.
- Behavior: closes with Escape, traps Tab and Shift+Tab, and restores trigger focus.
- Data: an `Experiment` record. Duration rendering follows the same valid/unavailable/invalid rules.

### `DataTable`

- Purpose: render accessible sortable tables with pagination and empty-state support.
- Props: `columns`, `data`, `getRowKey`, optional `pageSize`, `caption`, `emptyTitle`, `emptyMessage`, `emptyAction`, and `tableLabel`.
- Accessibility: column sort state uses `aria-sort`; pagination is in a labeled navigation region.

### `MetricCard`

- Purpose: show a label, value, detail, and unavailable state.
- Props: `label`, `value`, and `detail`.
- Data requirement: `null`, `undefined`, or an empty string renders as unavailable.

### `SearchInput` and `FilterPanel`

- Purpose: provide controlled search and select-filter fields with clear actions.
- Props: labels, IDs, values, change handlers, and filter options.
- Accessibility: labels are associated with native controls; clear controls use accessible names.
- Public interfaces: `SearchInputProps` and `FilterPanelProps<T>`.

### `StatusBadge`

- Purpose: display normalized synthetic experiment status labels and tones.
- Props: `status: string`.
- Unknown status values display as `Unknown`.

## Shared UI state components

`LoadingState`, `ErrorState`, `EmptyState`, and `PartialDataNotice` provide consistent status and alert semantics. `EmptyState` is also used by the overview page to identify unavailable live data honestly.

## Utility and validation exports

- `DashboardDataState<T>` is exported from `src/components/index.ts` and defines provisional loading, error, empty, partial, and success UI states.
- `Experiment`, `ExperimentStatus`, and `ExperimentStatusFilter` are exported from `src/components/index.ts`.
- `isExperimentArray`, `isExperiment`, and `isExperimentStatus` are package exports; implementation paths are `src/lib/experiment-validation.ts`.
- `classifyExperimentDuration`, `summarizeExperimentDuration`, `formatExperimentDuration`, and `formatExperimentDurationValue` are package exports; implementation paths are `src/lib/experiment-duration.ts`.

## Accessibility and responsive behavior

- Native labels and buttons are used for search, filtering, sorting, pagination, and dialog actions.
- Sortable columns expose `aria-sort`; pagination is in a labeled navigation region.
- The details dialog contains keyboard focus, closes on Escape or the backdrop, and restores focus to its trigger.
- Opening the dialog prevents page-body scrolling until the dialog closes.
- Narrow layouts stack controls and details fields and keep the table in a horizontal scroll container.
- Global focus-visible styles provide keyboard focus feedback.

## Testing

From `frontend/`:

```bash
pnpm test
pnpm lint
pnpm exec tsc --noEmit
pnpm build
pnpm exec playwright test --project=chromium
```

Run all commands without starting a live backend or API integration.
