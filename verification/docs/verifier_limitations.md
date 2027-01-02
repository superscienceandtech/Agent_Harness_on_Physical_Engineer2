# Verifier limitations (1 Jan 2027)

- Integration: a search for Python import lines on `develop`, outside
  `verification/`, found nothing that imports this verifier. So it is not shown
  to run inside the integrated runtime. Other kinds of loading were not searched.
- No real runtime, planner or solver output has been tested.
- Test cases, the second method and the checker have the same author, so they
  can share blind spots. No independent person has reviewed the expected answers.
- Only beam moment and cable voltage drop can be recomputed.
- Solution checks cover linear problems. "optimal" is not proven to be best.
- Tolerance for limits is now 0.000001, plus a tiny rounding allowance on very
  large numbers. The team lead has not approved this rule.
- Plan, solver and report formats are drafts.
- Educational checks, not certified engineering review.
