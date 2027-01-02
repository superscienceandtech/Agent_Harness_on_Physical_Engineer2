# Failure taxonomy

A failure taxonomy is a list of the kinds of mistakes, so each problem gets a label.
"Correctness" means the answer is wrong. "Deliverable" means the answer is
incomplete or badly formed, even if the number is right.

| Type | Name | Group | Example | Checks | Severity |
|---|---|---|---|---|---|
| F1 | Wrong value | Correctness | Moment 54 instead of 45 | A1, S5 | Critical |
| F2 | Wrong or missing unit | Correctness | mm given where m is expected | A2 | High |
| F3 | Missing or conflicting input | Correctness | Two different spans | A3 | High |
| F4 | No source | Deliverable | A number with no source text | A4 | Medium |
| F5 | Bad format or identifier | Deliverable | Missing field, empty id, no acceptance check | A5, P1, P2, P5, S1 | Medium |
| F6 | Physically impossible | Correctness | Negative span | A6 | Medium |
| F7 | Broken plan logic | Correctness | Steps waiting for each other | P3, P4, P6 | Critical |
| F8 | Broken constraint or bound | Correctness | Hard limit exceeded | S2, S3, S4 | Critical |
| F9 | Unproven claim | Correctness | "infeasible" without proof | S5, S6 | High |
| F10 | Checker failure | Tool defect | Gigantic number stops the checker (fixed in 0.3) | X0 | High |
| F11 | Missing or unreadable file | Deliverable | Empty or broken JSON | D1, D2, D3 | High |
