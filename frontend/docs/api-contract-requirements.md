# Frontend and Backend Integration Architecture

**Status: NOT APPLICABLE — The frontend does not integrate directly with a backend HTTP API.**

## Backend communication

- The backend exposes a WebSocket server bound to `0.0.0.0:$PORT`.
- Only the official evaluator communicates with this WebSocket server.
- The frontend does not call the backend WebSocket server directly.
- No frontend HTTP base URL, REST endpoint, DTO, CORS configuration, or backend API authentication is required.

## Model API credentials

- The model API credential is configured through the `model_api` section of `submission.yaml`.
- The evaluator proxy handles the model API credential and related communication.
- Never place model API credentials in frontend code, browser environment variables, committed files, screenshots, or public documentation.
- Never share credentials in chat or commit them to the repository.

## Frontend data policy

- The dashboard remains disconnected from official evaluator results unless an approved data-delivery mechanism is introduced.
- The `/experiments` dashboard may use synthetic fixtures for UI development and testing.
- Synthetic content must remain visibly labelled:

  `SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS`

- Never present synthetic fixtures as official competition results.
- Use only Tayef's verified evaluator data in the final write-up and official demo.
- Do not invent or infer official evaluation results.

## Scope and future changes

- Do not implement a frontend HTTP API client, API key authentication, or REST endpoints for the current backend architecture.
- Revisit this document only if the team formally approves a different frontend data-delivery architecture.
- Any future integration must document its approved data source, ownership, security requirements, and contract before implementation.
