# Architecture Diagram (DRAFT v0.1)
Owner: Mahbuba (drawing) / Yousuf (must verify)
Status: DRAFT - based on the team course documents, NOT yet checked against the real code

```mermaid
flowchart TD
  A[Task intake] --> B[File discovery]
  B --> C[Evidence index]
  C --> D[Context builder and retrieval]
  D --> E[Planner]
  E --> F[Tool router and sandboxed tools]
  F --> G[Draft deliverable]
  G --> H{Independent verifier}
  H -- pass --> I[Schema and provenance gate]
  I --> J[Final artifact pack]
  H -- fail --> K[Bounded repair]
  K --> F
  K -. retries used up .-> L[Report as incomplete]
```

## How to read it
- Boxes are steps. Arrows show the order.
- The diamond is a check. Pass goes forward. Fail goes to repair.
- Repair is limited, so it cannot loop forever.

## Checklist before it goes in the writeup
- [ ] Yousuf confirms it matches the implemented code
- [ ] Every box exists as a real module
- [ ] Verification boundaries are clearly marked
