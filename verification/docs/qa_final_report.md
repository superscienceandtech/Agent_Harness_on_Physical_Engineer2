# Final verification test results

Owner: Riana (Research & Verification). Covers the 29 Dec and 1 Jan milestones.
Run: 2027-01-02T15:46:31Z. Python 3.14.10.

## Summary

| Measure | Result |
|---|---|
| Planted mistakes caught | 18 of 18 |
| Tricky cases handled | 8 of 8 |
| False alarms on correct answers | 0 of 8 |
| Crashes | 0 |

## Open failures

| Case | Type | What we tried | Expected check | What happened |
|---|---|---|---|---|

(An empty table means no case is open.)

## Change since the 26 Dec report

On 26 Dec the 8 tricky cases were open (2 crashes). Version 0.3 fixes them.
ADV-03 now expects check A3 (the number is rejected as input), not A6.
The 26 Dec report stays unchanged in `docs/qa_report.md`.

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
| ADV-01 | F5 | beam | empty task_id | OK |
| ADV-02 | F5 | plan | empty plan_id | OK |
| ADV-03 | F10 | beam | gigantic whole number | OK |
| ADV-04 | F10 | beam | gigantic decimal number | OK |
| ADV-05 | F5 | solution | two constraints share one id | OK |
| ADV-06 | F5 | solution | extra unknown variable | OK |
| ADV-07 | F9 | solution | objective claimed, none defined | OK |
| ADV-08 | F8 | solution | limit broken by 500 on a huge number | OK |

Run IDs and input hashes for each case are in `docs/qa_final_results.json`.

## Limits of these results

- Synthetic data only. No runtime, planner or solver output from the team was tested.
- The cases were written by the same owner as the checker, so blind spots are possible.
- ADV cases were added after probing the checker for weak points.
- Plan, solution and report formats are still drafts.
- These are educational checks, not certified engineering review.

## Reproduce

From `verification/`: `python3 -m qa.run_qa` and `pytest -q`.
