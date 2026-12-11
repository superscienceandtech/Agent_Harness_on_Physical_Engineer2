# PLE Vanguard frontend

The frontend is a Next.js App Router dashboard skeleton. It presents no benchmark results or fabricated operational metrics: unavailable values remain empty until a confirmed source supplies them.

## Current architecture

- `src/app/layout.tsx` owns the document shell, Geist fonts, and metadata.
- `src/app/page.tsx` is a server-rendered overview. It currently co-locates page composition and small presentational components (`SectionCard`, `EmptyState`) because the dashboard has one page and no interactive state.
- `src/app/globals.css` contains shared colors, responsive layout, focus styling, and component presentation.
- `src/lib/dashboard-state.ts` defines a provisional, generic UI state union. It is independent of backend schemas and is not yet wired to the static page.
- There is no API client or backend integration. No URL, endpoint, request shape, or response type has been assumed.

## Dashboard sections

The overview page contains in-page navigation for Overview, Tasks, Runs & Progress, Evaluation, Failure Analysis, and Artifacts & Verification. The sidebar uses native anchors, which are keyboard operable and work without client-side state. Sections currently show explicit empty states; the metric cards show unavailable values rather than invented results.

## State ownership

The current page has no runtime data state. Once an API contract is approved, page-level data loading should be owned in a focused data-access boundary, with view state passed into presentational components. `DashboardDataState<T>` is a provisional UI-facing pattern for loading, error, empty, partial, and success states only; `T` and error content must be based on the confirmed integration design. Replace or refine it if Yousuf's architecture contract calls for a different model. Error messages shown to users should be understandable and should not expose raw server details.

## API integration prerequisites and open questions

Do not begin integration until Yousuf and Rafi confirm the contract. Yousuf owns architecture and API contract decisions; Rafi owns backend and runtime interfaces.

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

From `frontend/`, run `pnpm dev` and open `http://localhost:3000`. Validate with `pnpm lint`, `pnpm exec tsc --noEmit`, and `pnpm build`.
