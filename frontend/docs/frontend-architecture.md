# Frontend Architecture

**Status:** Draft — implementation-based
**Scope:** PLE Vanguard frontend only
**Data status:** Synthetic experiment data; no live competition data
**Last reviewed:** 24 December 2026

## 1. Purpose

This document describes the frontend architecture based on the currently
implemented source code.

It does not describe an implemented backend, competition runtime, or
approved live API integration.

## 2. Application Structure

The frontend uses the Next.js App Router.

The root layout provides:
- Application metadata.
- Geist font configuration.
- Global CSS.
- Shared HTML and body structure.

The application has two main pages:

1. `/` — Main dashboard overview.
2. `/experiments` — Synthetic experiment dashboard.


## 3. Main Dashboard

The main dashboard is implemented in `src/app/page.tsx`.

It provides static dashboard sections for tasks, runs, evaluation,
failure analysis, artifacts and verification. These sections currently
show explicit empty states because live competition data is unavailable.

## 4. Experiment Dashboard

The `/experiments` page uses synthetic demonstration data.

Its current data flow:
1. `demo-experiments.ts` provides 12 synthetic records.
2. `demo-experiment-adapter.ts` exposes the records as dashboard state.
3. `experiments/page.tsx` passes the state to `ExperimentDashboard`.
4. `experiment-validation.ts` validates the experiment data.
5. `ExperimentDashboard` provides search, filtering, pagination and details.
6. `experiment-figures.tsx` renders synthetic status and duration figures.

These records are not official competition results.


## 5. Shared UI Components

The dashboard uses shared UI state components:

- `LoadingState` provides loading feedback.
- `ErrorState` displays error feedback and an optional action.
- `EmptyState` communicates that no data is available.
- `PartialDataNotice` communicates incomplete data.

The `active-section-nav.tsx` component provides dashboard navigation
using native anchors and browser observation APIs.

## 6. API Boundary

The API transport helper is implemented in `src/lib/api-client.ts`.

It supports:
- Configurable HTTP base URLs.
- JSON request and response handling.
- Request cancellation through `AbortSignal`.
- HTTP, network, invalid-response and request error categories.
- HTTP 204 responses.

It does not currently provide approved endpoint definitions,
authentication integration or runtime response schema validation.

The API client is not connected to the production dashboard.
Live integration remains blocked pending Yousuf's API contract approval
and Rafi's backend/runtime confirmation.


## 7. Frontend Data Flow

```mermaid
flowchart TD
    A["Next.js App Router"] --> B["Main Dashboard"]
    A --> C["Experiments Page"]
    C --> D["Synthetic Experiment Adapter"]
    D --> E["12 Synthetic Records"]
    D --> F["DashboardDataState"]
    F --> G["ExperimentDashboard"]
    G --> H["Search, Filters and Pagination"]
    G --> I["Synthetic Figures 1 and 2"]
    J["API Transport Helper"] -. "Not connected" .-> K["Future Approved API"]
```

## 8. Verification and Limitations

This architecture describes the currently implemented frontend only.

- No implemented competition backend or runtime is documented here.
- Live task, run and evaluation records are not connected.
- Official benchmark figures are not available through this frontend.
- The verification checklist is not an operational runtime verifier.
- Production API integration has not been completed.

Synthetic experiment figures are frontend demonstration outputs only.

## 9. Related Documentation

- `api-contract-requirements.md`
- `api-integration-readiness-checklist.md`
- `frontend-handover.md`
- `figure-draft-specification.md`
