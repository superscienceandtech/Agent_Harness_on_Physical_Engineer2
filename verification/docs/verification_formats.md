# Draft formats for independent verification (v0.1, needs approval)

Written by Riana (Verification), 23 Dec 2026. These are DRAFT formats, made so
the verifier can be tested now with synthetic data. If the runtime, planner or
solver already use other formats, the checker will be adapted to them.
The verifier only reads these structures. It never reads private code.

## Plan (from the planner)

```json
{
  "plan_id": "SYN-PLAN-001",
  "goal": "Verify a beam moment",
  "steps": [
    {"id": "s1", "dependencies": [],
     "expected_output": "extracted loads", "acceptance_check": "units present",
     "status": "pending"},
    {"id": "s2", "dependencies": ["s1"],
     "expected_output": "moment value", "acceptance_check": "matches recomputation",
     "status": "pending"}
  ]
}
```

- `status` is optional. Allowed: pending, running, blocked, failed, verified, complete.
- Checks: P1 format, P2 duplicate ids, P3 unknown dependency, P4 circular dependency,
  P5 missing expected output or acceptance check, P6 status consistency.

## Problem and solution (from the solver)

```json
{
  "problem_id": "SYN-LP-001",
  "variables": {"x": {"lower": 0, "upper": 3}, "y": {"lower": 0, "upper": null}},
  "constraints": [
    {"id": "c1", "coeffs": {"x": 1, "y": 1}, "op": "<=", "rhs": 4, "kind": "hard"}
  ],
  "objective": {"sense": "max", "coeffs": {"x": 3, "y": 2}}
}
```

```json
{"status": "optimal", "values": {"x": 3, "y": 1}, "objective_value": 11}
```

- `op`: "<=", ">=" or "==". `kind`: "hard" or "soft". `objective` is optional.
- `status`: optimal, feasible, infeasible, unknown, timeout.
- Version 0.2 checks linear problems only.
- Checks: S1 format, S2 bounds, S3 hard constraints, S4 soft constraints,
  S5 objective value, S6 status claims.

## Verification report (written by the verifier)

```json
{
  "report_version": "1.0",
  "run_id": "uuid",
  "kind": "result | plan | solution",
  "timestamp_utc": "2026-12-23T10:00:00Z",
  "checker_version": "0.3",
  "input_hash": "sha256:...",
  "status": "PASS | WARNING | UNKNOWN | FAIL",
  "finding_counts": {"FAIL": 0, "WARNING": 0, "UNKNOWN": 0},
  "findings": [{"check": "A1", "status": "FAIL", "severity": "Critical", "message": "..."}]
}
```

For `kind = solution`, the hashed input is `{"problem": ..., "solution": ...}`.

## Questions for Yousuf

1. Do the planner and solver already have an output format? If yes, please share a sample.
2. Is the draft above acceptable as the starting point?
3. May I use only synthetic examples and the agreed format (no private code)?
