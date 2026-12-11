# API contract requirements

**Status: PENDING — No endpoint, DTO, or response schema is approved yet.** Do not implement API calls or connect the dashboard until Yousuf and Rafi confirm the items below. Every contract detail in this document is unconfirmed.

## API ownership and base URL

- **PENDING — Yousuf:** Confirm the API contract owner and approve the base URL for each environment (development, staging, production).
- **PENDING — Yousuf and Rafi:** Confirm whether the frontend calls the API from the browser or through a server-only Next.js boundary, including any proxy requirement.
- **PENDING — Yousuf:** Confirm API versioning and how breaking contract changes will be communicated.

## Authentication and environment configuration

- **PENDING — Yousuf and Rafi:** Specify the authentication method, token acquisition/refresh behavior, and required scopes or roles.
- **PENDING — Yousuf:** Approve environment variable names and identify which values are public versus server-only. Do not place secrets in client-visible variables.
- **PENDING — Rafi:** Confirm any session, CORS, or runtime constraints affecting frontend requests.

## Endpoints and HTTP methods

- **PENDING — Yousuf and Rafi:** Provide approved paths and HTTP methods for tasks, runs, evaluations, failures, artifacts, logs, and verification.
- **PENDING — Yousuf:** Specify query/path parameters, filters, sorting, and any required headers for each operation.
- **PENDING — Rafi:** Confirm which resources and operations are actually implemented and available in each environment.

## Request and response schemas

- **PENDING — Yousuf:** Provide versioned request, success-response, and error-response schemas for each approved operation.
- **PENDING — Yousuf and Rafi:** Confirm stable identifiers and relationships among task, run, model, evaluation, failure, artifact, and verification records.
- **PENDING — Rafi:** Confirm field availability, nullability, units, numeric precision, timestamp format/time zone, and when fields are populated.
- **PENDING — Yousuf:** Confirm how schema changes and unknown fields should be handled by clients.

## Task and run status vocabulary

- **PENDING — Rafi:** List every task and run status, its meaning, and allowed transitions, including terminal and retryable states.
- **PENDING — Yousuf:** Confirm the canonical values and whether status values are case-sensitive or extensible.
- **PENDING — Yousuf and Rafi:** Define how queued, running, cancelled, timed-out, and partially completed work is represented, if supported.

## Evaluation and failure data

- **PENDING — Rafi:** Confirm evaluation result fields, score scales/directions, aggregation rules, and when results are considered final.
- **PENDING — Rafi:** Define failure categories, severity, retryability, and links to the corresponding task/run.
- **PENDING — Yousuf and Rafi:** Confirm availability and units for runtime/latency, input/output tokens, token cost, and model ID; identify which values may be absent.
- **PENDING — Yousuf:** Confirm verification status vocabulary and how verification evidence is referenced.

## Artifact and log access

- **PENDING — Rafi:** Specify how artifact and log references are returned and accessed, including authorization requirements.
- **PENDING — Rafi:** Confirm URL lifetime, size/type limits, download or streaming behavior, and availability guarantees.
- **PENDING — Yousuf and Rafi:** Define redaction rules and confirm whether artifact/log content may be rendered or downloaded by dashboard users.

## Pagination, retries, and error handling

- **PENDING — Yousuf:** Specify pagination mechanism, page limits, continuation tokens, and total-count behavior.
- **PENDING — Yousuf and Rafi:** Define rate limits, retryable responses, backoff guidance, request timeouts, and idempotency expectations.
- **PENDING — Yousuf:** Provide the error envelope and stable error codes, including authentication, validation, unavailable service, and partial failure cases.
- **PENDING — Yousuf and Rafi:** Confirm how the frontend should distinguish empty results from unavailable or incomplete data.

## Data refresh and update behavior

- **PENDING — Rafi:** Confirm whether updates are polling-based, event-driven, or available only on manual refresh; do not assume a mechanism.
- **PENDING — Yousuf and Rafi:** If polling or events are supported, specify cadence, subscription/auth requirements, ordering, deduplication, and disconnect recovery.
- **PENDING — Yousuf:** Define cache/freshness expectations and whether stale data may be shown while refreshing.
- **PENDING — Rafi:** Confirm expected update latency and behavior when a task or run changes state during a dashboard session.

## Integration gate

API integration can begin only after Yousuf approves the API contract and Rafi confirms backend/runtime availability and behavior. Record the agreed contract and version before adding frontend endpoints, DTOs, or response types. Until then, keep the dashboard disconnected and do not represent synthetic values as real results.
