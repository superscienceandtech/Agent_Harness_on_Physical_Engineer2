# Frontend Data-Delivery Requirements

**Current status: NOT APPLICABLE — No direct frontend-to-backend HTTP integration.**

## 1. Confirmed Current Architecture

- The backend exposes a WebSocket server bound to `0.0.0.0:$PORT`.
- Only the official evaluator communicates with the backend WebSocket server.
- The frontend does not directly connect to the backend WebSocket server.
- The frontend does not call backend HTTP or REST endpoints.
- No frontend REST base URL, HTTP endpoint, CORS configuration, backend API key, or HTTP authentication is required under the current architecture.
- The model is declared in `model_api` in `submission.yaml`. No credential is stored there; the evaluator provides model access through its proxy.
- Model API credentials must never be placed in frontend code, browser-visible environment variables, committed files, screenshots, or public documentation.

## 2. Future / Conditional Data-Delivery Requirements

The dashboard currently has no connection to official evaluator results.

If the team formally approves a future mechanism for delivering verified evaluator data to the frontend, the following requirements must be clarified before implementation.

These are conditional data requirements, not pending REST API integration tasks.

### 2.1 Runtime Lifecycle and Status

- **PENDING — Runtime:** Confirm available task and run identifiers and their relationships.
- **PENDING — Runtime:** Document lifecycle states, meanings, and allowed transitions.
- **PENDING — Runtime:** Clarify cancellation, retry, timeout, partial completion, and terminal-state behavior.

### 2.2 Evaluation and Metrics

- **PENDING — Runtime:** Confirm authoritative evaluation result fields, score scales, direction, and aggregation rules.
- **PENDING — Runtime:** Confirm availability and units for runtime/latency, input/output tokens, token cost, and model ID.
- **PENDING — Runtime:** Identify nullable, unavailable, provisional, and final values.

### 2.3 Failures, Logs, and Evidence

- **PENDING — Runtime:** Confirm failure categories, severity, retryability, and associated task/run identifiers.
- **PENDING — Runtime:** Clarify which structured logs and diagnostic information are available.
- **PENDING — Runtime:** Confirm how artifacts and verification evidence are referenced and accessed.
- **PENDING — Runtime:** Document access restrictions, evidence URL lifetime, size/type limits, and redaction requirements.

### 2.4 Data Availability and Updates

- **PENDING — Architecture/Runtime:** Confirm whether an approved data-delivery mechanism will exist for the dashboard.
- **PENDING — Architecture/Runtime:** If data delivery is approved, define freshness, update behavior, ordering, and recovery expectations.
- **PENDING — Architecture/Runtime:** Clarify how empty, unavailable, incomplete, and stale data should be distinguished.

## 3. Approval and Implementation Gate

No frontend data integration should begin based on assumptions.

Before implementing any future data-delivery mechanism, the team must:

1. Formally approve the data source and delivery architecture.
2. Identify ownership and access boundaries.
3. Confirm the available runtime data and evidence.
4. Document the required data contract and security constraints.
5. Agree on validation and testing expectations.

A future approval does not automatically imply REST or HTTP integration. The implementation must follow the specifically approved architecture.

## 4. Synthetic Data and Official Results Policy

- The `/experiments` dashboard may use synthetic fixtures for UI development and testing.
- Synthetic content must remain visibly labelled:

  `SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS`

- Never present synthetic fixtures as official competition results.
- Use only Tayef's verified evaluator data in the final write-up and official demo.
- Do not invent or infer official evaluation results.

## 5. Current Decision

**Direct frontend-to-backend HTTP integration: NOT APPLICABLE.**

The current backend is evaluator-facing and WebSocket-based. The frontend remains a separate dashboard. Runtime data questions are retained as conditional requirements for any formally approved future data-delivery mechanism.
