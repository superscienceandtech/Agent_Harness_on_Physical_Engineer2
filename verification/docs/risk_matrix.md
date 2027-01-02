# Output risk matrix (1 Jan 2027, checker 0.3)

## Meaning of the results

| Result | Meaning |
|---|---|
| PASS | The checks ran and found nothing wrong. It does not prove the answer is right. |
| FAIL | Something is wrong. |
| UNKNOWN | The checker could not decide. Treat it as not passed. |
| WARNING | A person should review it. Treat it as not passed. |

If several apply, the order is FAIL, UNKNOWN, WARNING, PASS.

## Risks

| Risk | Check | Result | Tests |
|---|---|---|---|
| Missing or empty deliverable | D1 | FAIL | T_RISK_01, 02 |
| Malformed file | D2 | FAIL | T_RISK_03 |
| Unit mismatch | A2 | FAIL | T_RISK_11, T_UNIT_01 to 03 |
| Contradictory value | A3, D2 | UNKNOWN for two input values, FAIL for a repeated file key | T_RISK_04, 10 |
| Absent evidence (no source) | A4 | WARNING | T_RISK_12, T_TRACE_01 |
| Parser failure or file too large | D3 | UNKNOWN | T_RISK_06, 07 |
| Timeout or unproven solver claim | S6 | UNKNOWN | T_RISK_09 |
| Checker itself breaks | X0 | UNKNOWN | T_RISK_08 |

`check_deliverable` only says a file is present and readable JSON. The content
still needs `verify`, `check_plan` or `check_solution`.
