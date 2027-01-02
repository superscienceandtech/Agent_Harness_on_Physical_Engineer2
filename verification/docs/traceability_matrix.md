# Requirements-to-tests matrix

Status: 22 Dec 2026 version. Synthetic data only. Owner: Riana (Verification).

How to read it: each requirement (VR-xx) is checked by one or more check IDs
in the code, and each check ID is proven by named tests. A requirement with
no test would be a gap. There are none in this version.

VR-01 to VR-07 were written on 18 Dec. VR-08 to VR-11 are new.
Check IDs: A = result checks, P = plan checks, S = solution checks.

| Req | What the verifier must do | Check | Tests that prove it | Severity if broken |
|---|---|---|---|---|
| VR-01 | Recompute the number independently and compare with a stated tolerance (0.1 percent) | A1 | `T_PASS_01`, `T_ARITH_01` to `T_ARITH_04`, `T_PROP_01`, `T_PROP_02` | Critical |
| VR-02 | Catch wrong or missing units on every input and on the result | A2 | `T_UNIT_01` to `T_UNIT_03` | High |
| VR-03 | Flag a missing input. Never guess it | A3 | `T_MISS_01`, `T_MISS_02` | High |
| VR-04 | Flag conflicting input values for review. Never PASS | A3 | `T_CONF_01` | High |
| VR-05 | Report an input that has no source | A4 | `T_TRACE_01` | Medium |
| VR-06 | Reject results that are not in the agreed format | A5 | `T_SCHEMA_01`, `T_SCHEMA_02` | Medium |
| VR-07 | Reject values that make no physical sense, and accept edge values that are valid | A6 | `T_BOUND_01` to `T_BOUND_04` | Medium |
| VR-08 | Reuse the same checks for a different calculation (cable voltage drop) and refuse the wrong checker | A1 to A6 | `T_CABLE_01` to `T_CABLE_10`, `T_CABLE_PROP_01`, `T_CABLE_PROP_02` | High |
| VR-09 | Reject a plan that is malformed, has duplicate or unknown steps, has no acceptance check, or has inconsistent step status | P1, P2, P3, P5, P6 | `T_PLAN_01` to `T_PLAN_07`, `T_PLAN_12` to `T_PLAN_16` | High |
| VR-10 | Detect circular dependencies and never flag a valid shared dependency | P4 | `T_PLAN_08` to `T_PLAN_11`, `T_PLAN_17`, `T_PLAN_PROP_01`, `T_PLAN_PROP_02` | Critical |
| VR-11 | Recompute every constraint, bound and objective of a solver answer. Never accept "infeasible", "unknown" or "timeout" as a PASS | S1 to S6 | `T_SOL_01` to `T_SOL_19`, `T_SOL_PROP_01`, `T_SOL_PROP_02` | Critical |
| VR-12 | Produce a machine-readable report with run ID, input hash, checker version and timestamp | report.py | `T_REP_01` to `T_REP_09` | Medium |
| VR-14 | Answer UNKNOWN, never PASS, when the checker cannot decide or breaks | X0, A1, S3, S5, S6 | `T_RISK_06` to `T_RISK_10`, `T_RISK_13`, `T_RISK_14` | Critical |
| VR-15 | Report a missing, empty, malformed or self-contradicting deliverable file | D1 to D3 | `T_RISK_01` to `T_RISK_07` | High |
| VR-16 | Agree with a second calculation method (exact fractions) | `qa/second_check.py` | `T_SECOND_01` | High |
| VR-13 | Measure how many planted mistakes are caught, check for false alarms and record open failures | seeded-defect run (`qa/`) | `T_QA_01` to `T_QA_04` | High |

## Tolerances and assumptions

- Result tolerance: relative 1e-3 (0.1 percent), absolute 1e-9 (only matters when the expected answer is 0).
- Constraint tolerance for solutions: 1e-6, scaled up for large numbers.
- Solution checks cover linear problems only (version 0.2).
- Plan, solution and report formats are drafts until Yousuf approves them. See `docs/verification_formats.md`.

## Known limits (not hidden)

- "optimal" is only checked for feasibility and for the objective value. We do not prove it is the best answer.
- "infeasible", "unknown" and "timeout" are reported as UNKNOWN, because recomputation cannot prove them.
- Matrix updated 1 Jan 2027 for checker version 0.3.
- No tests yet on real runtime output, because the real output format is not confirmed.
- Matrix IDs VR-01 to VR-07 follow the labels used in the 18 Dec tests. Compare them with `verification_strategy.md` before sign-off.
