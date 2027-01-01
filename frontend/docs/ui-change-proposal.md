# Day 2 — Frontend UI Change Proposal

**Date:** 1 January 2027
**Owner:** Frontend Lead
**Status:** Reviewed — No UI change recommended

## 1. Purpose

Review the existing frontend dashboard and assess whether low-risk UI
improvements are justified for run status, failure classification,
evidence links, and artifact validity.

## 2. Current Architecture

The backend exposes an evaluator-facing WebSocket server. The official
evaluator communicates with that server. The frontend does not directly
connect to the backend through HTTP or WebSocket.

The current frontend is a standalone dashboard and presentation layer.
No new backend integration is proposed in this review.

## 3. Existing UI Capabilities

The reviewed experiment dashboard and details dialog already provide:

- Experiment status badges and status summary metrics.
- Status filtering and experiment search.
- Experiment details, including ID, status, creation time, duration,
  model, and dataset.
- Loading, error, empty, and invalid-data states.
- Synthetic status and duration visualizations.
- A visible warning:
  `SYNTHETIC DEMO DATA — NOT OFFICIAL COMPETITION RESULTS`

The existing run-status presentation should be retained.

## 4. Improvement Assessment

| Area | Review finding | Recommendation |
|---|---|---|
| Run status | Already represented by status badges, metrics, and filters. | Retain existing UI. |
| Failure classification | No failure category or classification is shown in the reviewed dashboard and details dialog. | Defer until an approved taxonomy and verified data are available. |
| Evidence links | No evidence reference or link is shown in the reviewed details dialog. | Defer until official evidence references, access rules, and redaction requirements are confirmed. |
| Artifact validity | No artifact validity state is shown in the reviewed dashboard and details dialog. | Defer until authoritative validation rules and artifact references are confirmed. |

## 5. Decision

No new UI feature will be implemented as part of the Day 2 review.

Adding failure categories, evidence links, or artifact-validity indicators
without verified source data and approved field definitions could create
misleading information.

The current dashboard and its synthetic fixtures will be preserved.
The synthetic-data warning must remain visible.

Synthetic demo data must never be presented as official evaluator results.
Only Tayef's verified data may be used for official demonstrations and
the final write-up.

## 6. Conditions for Future Implementation

Reconsider the deferred UI improvements only after the team confirms:

1. The authoritative data source and approved delivery architecture.
2. Field definitions, status semantics, and failure classifications.
3. Official evidence and artifact references.
4. Access control, secret handling, and redaction requirements.
5. Verified sample data suitable for testing and presentation.

## 7. Next Steps

- **Day 3:** Implement only explicitly approved and justified UI changes.
  If approval or verified data is unavailable, prepare a UI Freeze Note.
- **Day 4:** Test with verified or clearly labelled synthetic data; check
  for misleading metrics and accidental secret exposure.
- **Day 5:** Freeze the UI and confirm that frontend changes do not affect
  backend build, memory, or runtime behavior.

---

**Review conclusion:** Retain the existing frontend. Defer additional
data-dependent UI features until their requirements and source data are
verified and approved.
