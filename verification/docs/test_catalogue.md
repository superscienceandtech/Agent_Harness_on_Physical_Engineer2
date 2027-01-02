# Test Catalogue and Validation Framework (v0.1)

**Owner:** Riana (Research & Verification)
**Milestone:** 18 Dec 2026, initial test cases and validation framework
**Related:** docs/verification_strategy.md

## 1. What this covers
A small verifier (`verification/verifier.py`) that checks one synthetic example: the maximum bending moment of a simply supported beam under a uniform load. The agent's answer is never trusted. The verifier recomputes it by a different method (SymPy, from equilibrium) and runs six checks:

| ID | Check |
|----|-------|
| A1 | Arithmetic matches the independent value |
| A2 | Units are the expected ones |
| A3 | Inputs are present, numeric and not in conflict |
| A4 | Every input has a source |
| A5 | Output has the required format |
| A6 | Values make physical sense |

## 2. How to run
1. Open a terminal in `verification/`.
2. Run `pytest -v`.
3. Expected: all tests pass (27 including the older warm-up tests).

## 3. Result statuses
- PASS: all checks ran and nothing was found.
- FAIL: a check found a wrong or invalid result.
- WARNING: needs human review (conflicting inputs, missing source, skipped check).
- Missing evidence is never turned into a PASS.

## 4. Test catalogue
Reference case worked by hand: w = 10 kN/m, L = 6 m, so M = 10 x 6^2 / 8 = 45 kN*m.

| Test ID | Requirement | What is changed in the good result | Expected report |
|---------|-------------|------------------------------------|-----------------|
| T-PASS-01 | Baseline | Nothing | PASS, no findings |
| T-ARITH-01 | VR-01 | Result 54.0 instead of 45.0 | FAIL, A1, Critical |
| T-ARITH-02 | VR-01 | Result 45.04 (0.089 percent off) | PASS |
| T-ARITH-03 | VR-01 | Result 45.05 (0.111 percent off) | FAIL, A1 |
| T-ARITH-04 | VR-01 | Result is text | FAIL, A1 |
| T-UNIT-01 | VR-02 | Span given as 6000 mm | FAIL, A2, arithmetic skipped |
| T-UNIT-02 | VR-02 | Result unit is N*m | FAIL, A2 |
| T-UNIT-03 | VR-02 | Load unit removed | FAIL, A2 |
| T-MISS-01 | VR-03 | Load removed | FAIL, A3, arithmetic not checked |
| T-MISS-02 | VR-03 | Span value is None | FAIL, A3 |
| T-CONF-01 | VR-04 | Span has two values [6, 6.5] | WARNING, A3, both values shown |
| T-TRACE-01 | VR-05 | Source for span removed | WARNING, A4 |
| T-SCHEMA-01 | VR-06 | Field "result" removed | FAIL, A5 |
| T-SCHEMA-02 | VR-06 | Whole result is None, text, list or number (4 cases) | FAIL, A5 |
| T-BOUND-01 | VR-07 | Span is 0 or -6 (2 cases) | FAIL, A6 |
| T-BOUND-02 | VR-07 | Load is -10 | FAIL, A6 |
| T-BOUND-03 | VR-07 | Load 0 and result 0 | PASS |
| T-BOUND-04 | VR-07 | Load 1e6, span 1e3, correct result | PASS |
| T-PROP-01 | VR-01 | Random loads and spans, correct result | Always PASS |
| T-PROP-02 | VR-01 | Random loads and spans, result 1 percent too high | Always FAIL, A1 |

The 20 test functions run as 24 cases.

## 5. Tolerances and assumptions
- Engineering results: relative difference of 0.1 percent (team recommendation, open to review).
- Exact zero results: absolute tolerance of 1e-9.
- Units must match exactly.
- All data is synthetic. The beam formula is a standard textbook result.

## 6. Known limitations
- Only one calculation type is covered so far (simply supported beam, uniform load).
- Units are compared as plain text, so "kN*m" and "kN.m" count as different.
- The check list is not yet connected to real harness output. That is the 22 Dec milestone.
- These are educational checks, not certified engineering review.

## 7. Adding a new test
1. Copy `good_result()` in `tests/test_verifier.py`.
2. Change one thing.
3. Assert the status and the check ID you expect.
4. Name it with the next free ID (for example T-UNIT-04) and add a row to the table above.

## Added 22 Dec 2026 (verification module)

Synthetic data only. Test IDs follow the same pattern as the 18 Dec catalogue.

| Group | IDs | What it covers | Type |
|---|---|---|---|
| Cable example | T-CABLE-01 to T-CABLE-10 | Correct pass, missing return wire, unit error, missing input, zero area, negative current, conflicting length, missing source, zero current, wrong checker | normal, negative, boundary |
| Cable properties | T-CABLE-PROP-01, T-CABLE-PROP-02 | Correct result always passes, 2 percent error always caught | property |
| Plan checks | T-PLAN-01 to T-PLAN-17 | Schema, duplicates, unknown dependency, self loop, 2-step and long cycles, shared dependency (no false alarm), acceptance checks, status rules, 3000-step plan | normal, negative, boundary |
| Plan properties | T-PLAN-PROP-01, T-PLAN-PROP-02 | Random loop-free plan always passes, added back-edge always caught | property |
| Solution checks | T-SOL-01 to T-SOL-19 | Hard and soft constraints, bounds, objective, equality, tolerance edges, infeasible/unknown/timeout never PASS, invalid numbers, malformed input, inputs unchanged | normal, negative, boundary |
| Solution properties | T-SOL-PROP-01, T-SOL-PROP-02 | Any feasible point passes, any c1 violation of 0.01 or more is caught | property |
| Report | T-REP-01 to T-REP-09 | Required fields, unique run ids, stable hash, UTC time, repeatable report, counts, save and reload, odd input | normal, boundary |

## Added 26 Dec 2026 (seeded-defect QA)

| Group | IDs | What it covers | Type |
|---|---|---|---|
| QA run | T-QA-01 to T-QA-04 | Unique case ids, all planted mistakes caught, no false alarms, open failures match the report | regression |

## Added 1 Jan 2027 (checker 0.3)

| Group | IDs | What it covers | Type |
|---|---|---|---|
| Output risks | T-RISK-01 to T-RISK-15 | Missing, empty, malformed and contradictory files, UNKNOWN results, huge numbers, empty ids | negative, adversarial |
| Second method | T-SECOND-01 | 400 random cases compared with exact fraction arithmetic | property |

Changed: T-CABLE-07, T-CONF-01, T-SOL-09, T-SOL-10 and T-SOL-17 now expect UNKNOWN instead of WARNING.
