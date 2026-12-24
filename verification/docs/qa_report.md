# First QA results and failure report

Owner: Riana (Research & Verification). Milestone: 26 Dec 2026.
Run: 2026-12-24T12:32:19Z. Python 3.14.10.

## Summary

| Measure | Result |
|---|---|
| Planted mistakes caught | 18 of 18 |
| Tricky cases handled | 0 of 8 |
| False alarms on correct answers | 0 of 8 |
| Crashes | 2 |

## Open failures

| Case | Type | What we tried | Expected check | What happened |
|---|---|---|---|---|
| ADV-01 | F5 | empty task_id | A5 | MISSED: PASS |
| ADV-02 | F5 | empty plan_id | P1 | MISSED: PASS |
| ADV-03 | F10 | gigantic whole number | A6 | CRASH: OverflowError |
| ADV-04 | F10 | gigantic decimal number | A1 | CRASH: OverflowError |
| ADV-05 | F5 | two constraints share one id | S1 | MISSED: PASS |
| ADV-06 | F5 | extra unknown variable | S1 | MISSED: PASS |
| ADV-07 | F9 | objective claimed, none defined | S5 | MISSED: PASS |
| ADV-08 | F8 | limit broken by 500 on a huge number | S3 | MISSED: PASS |

Severity and planned action (fixes are planned for 27 to 29 Dec):

| Cases | Severity | Planned action |
|---|---|---|
| ADV-03, ADV-04 | High | Catch overflow and report a finding instead of crashing |
| ADV-07 | High | Warn when an objective value is claimed but no objective exists |
| ADV-08 | High | Decide a tolerance rule for very large limits (needs team lead) |
| ADV-01, ADV-02, ADV-05, ADV-06 | Medium | Require non-empty ids, unique constraint ids, no unknown variables |

## All cases

| Case | Type | Checker | Description | Outcome |
|---|---|---|---|---|
| CLEAN-01 | clean | beam | correct beam | OK |
| CLEAN-02 | clean | beam | rounding inside tolerance | OK |
| CLEAN-03 | clean | beam | zero load | OK |
| CLEAN-04 | clean | cable | correct cable | OK |
| CLEAN-05 | clean | plan | correct plan | OK |
| CLEAN-06 | clean | plan | shared dependency, no loop | OK |
| CLEAN-07 | clean | solution | correct solution | OK |
| CLEAN-08 | clean | solution | corner point | OK |
| SD-01 | F1 | beam | wrong moment | OK |
| SD-02 | F1 | cable | return wire forgotten | OK |
| SD-03 | F1 | solution | wrong objective value | OK |
| SD-04 | F2 | beam | span in mm | OK |
| SD-05 | F2 | cable | wrong result unit | OK |
| SD-06 | F3 | beam | load missing | OK |
| SD-07 | F3 | beam | two different spans | OK |
| SD-08 | F4 | beam | source is a number | OK |
| SD-09 | F5 | beam | result field missing | OK |
| SD-10 | F5 | plan | no acceptance check | OK |
| SD-11 | F6 | beam | negative span | OK |
| SD-12 | F7 | plan | circular plan | OK |
| SD-13 | F7 | plan | unknown step | OK |
| SD-14 | F7 | plan | done before its dependency | OK |
| SD-15 | F8 | solution | hard constraint broken | OK |
| SD-16 | F8 | solution | bound broken | OK |
| SD-17 | F9 | solution | unproven 'infeasible' | OK |
| SD-18 | F9 | solution | timeout | OK |
| ADV-01 | F5 | beam | empty task_id | MISSED |
| ADV-02 | F5 | plan | empty plan_id | MISSED |
| ADV-03 | F10 | beam | gigantic whole number | CRASH |
| ADV-04 | F10 | beam | gigantic decimal number | CRASH |
| ADV-05 | F5 | solution | two constraints share one id | MISSED |
| ADV-06 | F5 | solution | extra unknown variable | MISSED |
| ADV-07 | F9 | solution | objective claimed, none defined | MISSED |
| ADV-08 | F8 | solution | limit broken by 500 on a huge number | MISSED |

Run IDs and input hashes for each case are in `docs/qa_results.json`.

## Limits of these results

- Synthetic data only. No runtime, planner or solver output from the team was tested.
- The cases were written by the same owner as the checker, so blind spots are possible.
- ADV cases were added after probing the checker for weak points.
- Plan, solution and report formats are still drafts.
- These are educational checks, not certified engineering review.

## Reproduce

From `verification/`: `python3 -m qa.run_qa` and `pytest -q`.
