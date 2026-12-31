# PLE Vanguard frontend

The frontend is a Next.js App Router dashboard skeleton. It presents no benchmark results or fabricated operational metrics: unavailable values remain empty until a confirmed source supplies them.

## Current architecture

- `src/app/layout.tsx` owns the document shell, Geist fonts, and metadata.
- `src/app/page.tsx` contains the server-rendered dashboard page and its page-level structure, including the dashboard sections.
- `src/components/dashboard-ui-states.tsx` provides reusable `EmptyState`, `LoadingState`, `ErrorState`, and `PartialDataNotice` components.
- `src/components/active-section-nav.tsx` provides client-side active-section tracking for the dashboard in-page navigation; its links remain native anchors.
- `src/app/globals.css` contains shared colors, responsive layout, focus styling, and component presentation.
- `src/lib/dashboard-state.ts` defines a provisional, generic UI state union. It is independent of backend schemas and is not yet wired to the static page.
- `src/lib/api-client.ts` provides an unused, backend-independent JSON transport. Its base URL and relative request path must be supplied by a future caller; it defines no endpoints, DTOs, authentication, or backend integration. Its generic response type is a compile-time assertion, not runtime schema validation; HTTP 204 resolves to `undefined`, while other successful responses must contain valid JSON.

## Dashboard sections

The overview page contains in-page navigation for Overview, Tasks, Runs & Progress, Evaluation, Failure Analysis, and Artifacts & Verification. The sidebar uses native anchors, which are keyboard operable and work without client-side state. Sections currently show explicit empty states; the metric cards show unavailable values rather than invented results.

## State ownership

The current page has no runtime data state. Once an API contract is approved, page-level data loading should be owned in a focused data-access boundary, with view state passed into presentational components. `DashboardDataState<T>` is a provisional UI-facing pattern for loading, error, empty, partial, and success states only; `T` and error content must be based on the confirmed integration design. Replace or refine it if Yousuf's architecture contract calls for a different model. Error messages shown to users should be understandable and should not expose raw server details.

## API integration prerequisites and open questions

Do not begin integration until Yousuf approves the API contract and Rafi confirms backend/runtime behavior. The transport helper is not connected to the dashboard and does not select an environment variable or base URL. No endpoint, DTO, response schema, or authentication method is approved. Track the integration prerequisites in `docs/api-contract-requirements.md`.

**Yousuf — architecture and API contract**

- What is the approved API base URL, and should calls run from the browser or a server-only Next.js boundary?
- What authentication mechanism and environment variable names are approved? Which values are public, and which must remain server-only?
- What are the endpoint paths, methods, query parameters, and pagination/filtering conventions for each dashboard resource?
- What are the exact response and error schemas, including stable IDs, nullable fields, timestamps/time zones, and status vocabularies?
- How should partial results, retries, rate limits, and API version changes be handled?

**Rafi — backend and runtime interfaces**

- Which task, run, evaluation, failure, artifact, log, and verification data are available, and when are they populated?
- Which fields are authoritative for model ID, score, runtime/latency, input/output tokens, token cost, failure type, and verification status?
- How are artifacts and logs accessed, what access control and URL lifetime apply, and what data must be redacted?
- What runtime limitations, availability guarantees, or request constraints should the frontend account for?

Do not add guessed endpoints or schemas. If synthetic fixtures are later used for layout work, label them visibly as synthetic and keep them out of real result views.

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

The experiment dashboard uses synthetic demo data, not official competition results. Live API integration remains pending the required API contract and backend/runtime approvals.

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

Do not replace this fixture with benchmark or operational results until the
API contract and runtime integration are approved.
