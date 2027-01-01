# PLE Vanguard frontend

The frontend is a Next.js App Router dashboard skeleton. It presents no benchmark results or fabricated operational metrics: unavailable values remain empty until a confirmed source supplies them.

## Current architecture

- `src/app/layout.tsx` owns the document shell, Geist fonts, and metadata.
- `src/app/page.tsx` contains the server-rendered dashboard page and its page-level structure, including the dashboard sections.
- `src/components/dashboard-ui-states.tsx` provides reusable `EmptyState`, `LoadingState`, `ErrorState`, and `PartialDataNotice` components.
- `src/components/active-section-nav.tsx` provides client-side active-section tracking for the dashboard in-page navigation; its links remain native anchors.
- `src/app/globals.css` contains shared colors, responsive layout, focus styling, and component presentation.
- `src/lib/dashboard-state.ts` defines a provisional, generic UI state union. It is independent of backend schemas and is not yet wired to the static page.
- `src/lib/api-client.ts` is an unused, backend-independent JSON transport helper. It is not connected to the backend or used by the current dashboard.

## Dashboard sections

The overview page contains in-page navigation for Overview, Tasks, Runs & Progress, Evaluation, Failure Analysis, and Artifacts & Verification. The sidebar uses native anchors, which are keyboard operable and work without client-side state. Sections currently show explicit empty states; the metric cards show unavailable values rather than invented results.

## State ownership

The current dashboard is not connected to official evaluator results. The backend exposes a WebSocket server for the official evaluator; the frontend does not connect to that server directly and has no backend HTTP API integration.

`DashboardDataState<T>` remains a generic UI-state pattern for loading, error, empty, partial, and success states. It does not define a backend contract or imply that live data is available.

## Backend and evaluator architecture

- The backend exposes a WebSocket server bound to `0.0.0.0:$PORT`.
- Only the official evaluator communicates with the backend WebSocket server.
- The frontend does not directly connect to the backend WebSocket server.
- The frontend does not call backend HTTP or REST endpoints.
- No frontend REST base URL, HTTP endpoint, DTO, CORS configuration, backend API key, or HTTP authentication is required under the current architecture.
- The model is declared in `model_api` in `submission.yaml`. No credential is stored there; the evaluator provides model access through its proxy.
- Model API credentials must never be placed in frontend code, browser-visible environment variables, committed files, screenshots, or public documentation.

See `docs/api-contract-requirements.md` and `docs/api-integration-readiness-checklist.md` for the confirmed architecture and integration scope.

## Future data-delivery requirements

The dashboard is not currently connected to official evaluator results.

Only if the team formally approves a future data-delivery mechanism, the following requirements and questions become applicable. They must be clarified against that approved architecture before any implementation.

**Conditional transport and contract questions (not current requirements):**

- Whether a data-delivery interface is needed and, if so, its approved transport and architecture.
- If an HTTP/REST interface is explicitly approved: its base URL, endpoints, request methods, and path/query parameters.
- Whether authentication or other access control is required for that approved interface, and how credentials would be provisioned and protected. No frontend/backend API key or HTTP authentication is required by the current architecture.
- Whether request/response DTOs or schemas are needed, including field definitions, types, required/optional fields, nullability, validation, and versioning.
- If JSON responses are approved: response content types, error formats, status handling, and runtime schema-validation requirements. The unused `src/lib/api-client.ts` helper currently provides transport only; its generic response type is a compile-time assertion, not runtime schema validation. HTTP 204 resolves to `undefined`, while other successful responses must contain valid JSON.

**Conditional runtime and data questions:**

- Available task and run identifiers and their relationships.
- Runtime lifecycle states, status meanings, and allowed transitions.
- Cancellation, retry, timeout, partial-completion, and terminal-state behavior.
- Authoritative evaluation result fields, score scales, direction, and aggregation rules.
- Availability and units for runtime/latency, input/output tokens, token cost, and model ID.
- Failure categories, severity, retryability, and associated task/run identifiers.
- Available structured logs and diagnostic information.
- Artifact and verification-evidence references, access restrictions, and redaction requirements.
- Data freshness, update behavior, ordering, recovery, and handling of empty, unavailable, incomplete, or stale data.

These items are conditional questions for a future, formally approved data-delivery design. They are not pending frontend REST endpoints, HTTP authentication, or a required direct backend connection under the current architecture. Approval of a data-delivery mechanism does not automatically imply REST or HTTP integration.

No frontend data integration should begin based on assumptions. The team must first approve the data source, delivery architecture, ownership, access boundaries, available runtime data, evidence, and security constraints.

## Synthetic data policy

The `/experiments` dashboard uses synthetic fixtures for UI development and testing only. It must visibly display:

`SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS`

Never present synthetic fixtures as official competition results. Use only Tayef's verified evaluator data in the final write-up and official demo. Do not invent or infer official results.

## Run and validate locally

From `frontend/`, install dependencies and start the development server:

    pnpm install
    pnpm dev

Open http://localhost:3000 in your browser.

Run the available checks:

    pnpm test
    pnpm e2e
    pnpm lint
    pnpm exec tsc --noEmit
    pnpm build

For focused tests:

    pnpm exec vitest run src/lib/api-client.test.ts
    pnpm exec playwright test e2e/experiment-dashboard.spec.ts

The experiment dashboard uses synthetic demo data, not official competition results. Direct frontend HTTP API integration is not applicable under the current evaluator-facing WebSocket architecture.

## Reusable components

Reusable component exports and implementation guidance are documented in
[`docs/component-package.md`](docs/component-package.md). The component
documentation includes synthetic-only limitations and duration validation
behavior.

## Routes

- `/` — engineering overview with explicitly unavailable live-data states.
- `/experiments` — synthetic-only experiment dashboard. It includes search,
  status filtering, sorting, pagination, status and duration summaries, and an
  accessible details dialog.

The `/experiments` route and duration/status figures preserve the warning:

`SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS`

Do not replace this fixture with benchmark or operational results unless
verified evaluator data is provided through an approved data-delivery mechanism.
