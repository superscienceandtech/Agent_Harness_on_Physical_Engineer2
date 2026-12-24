"""Seeded-defect cases: we plant one mistake and see if the verifier notices.

All data is synthetic (made up). Each case has:
  id, category (see docs/failure_taxonomy.md), kind, data, expect
expect is the check ID that should fire, or None for a correct (clean) case.
"""
import copy

BEAM = {
    "task_id": "SYN-BEAM-001",
    "inputs": {"w": {"value": 10, "unit": "kN/m"}, "L": {"value": 6, "unit": "m"}},
    "result": {"value": 45.0, "unit": "kN*m"},
    "sources": {"w": "synthetic spec, line 1", "L": "synthetic spec, line 2"},
}
CABLE = {
    "task_id": "SYN-CABLE-001",
    "inputs": {"I": {"value": 20, "unit": "A"}, "L": {"value": 50, "unit": "m"},
               "A": {"value": 6, "unit": "mm^2"},
               "rho": {"value": 0.0172, "unit": "ohm*mm^2/m"}},
    "result": {"value": 5.7333, "unit": "V"},
    "sources": {name: "synthetic spec" for name in ("I", "L", "A", "rho")},
}


def _step(step_id, deps=()):
    return {"id": step_id, "dependencies": list(deps), "expected_output": "output",
            "acceptance_check": "check", "status": "pending"}


PLAN = {"plan_id": "SYN-PLAN-001", "goal": "Verify a beam moment",
        "steps": [_step("s1"), _step("s2", ["s1"]), _step("s3", ["s2"])]}

PROBLEM = {
    "problem_id": "SYN-LP-001",
    "variables": {"x": {"lower": 0, "upper": 3}, "y": {"lower": 0, "upper": None}},
    "constraints": [
        {"id": "c1", "coeffs": {"x": 1, "y": 1}, "op": "<=", "rhs": 4, "kind": "hard"},
        {"id": "c2", "coeffs": {"x": 1, "y": 3}, "op": "<=", "rhs": 6, "kind": "hard"},
    ],
    "objective": {"sense": "max", "coeffs": {"x": 3, "y": 2}},
}
SOLUTION = {"status": "optimal", "values": {"x": 3, "y": 1}, "objective_value": 11}

_DELETE = object()


def _change(base, *edits):
    """Copy base and apply edits. Each edit is (path, new_value)."""
    data = copy.deepcopy(base)
    for path, value in edits:
        target = data
        for key in path[:-1]:
            target = target[key]
        if value is _DELETE:
            del target[path[-1]]
        else:
            target[path[-1]] = value
    return data


def _case(case_id, category, kind, data, expect, note):
    return {"id": case_id, "category": category, "kind": kind,
            "data": data, "expect": expect, "note": note}


def _solve(*edits, problem=None):
    return {"problem": problem or copy.deepcopy(PROBLEM),
            "solution": _change(SOLUTION, *edits)}


def _big_problem():
    return {"problem_id": "SYN-LP-BIG", "variables": {"x": {"lower": 0, "upper": None}},
            "constraints": [{"id": "c1", "coeffs": {"x": 1}, "op": "<=",
                             "rhs": 1e9, "kind": "hard"}]}


def all_cases():
    dup = _change(PROBLEM, (("constraints", 1, "id"), "c1"))
    no_objective = _change(PROBLEM, (("objective",), _DELETE))
    return [
        # Correct answers: the verifier must stay quiet.
        _case("CLEAN-01", "clean", "beam", _change(BEAM), None, "correct beam"),
        _case("CLEAN-02", "clean", "beam", _change(BEAM, (("result", "value"), 45.04)), None, "rounding inside tolerance"),
        _case("CLEAN-03", "clean", "beam", _change(BEAM, (("inputs", "w", "value"), 0), (("result", "value"), 0.0)), None, "zero load"),
        _case("CLEAN-04", "clean", "cable", _change(CABLE), None, "correct cable"),
        _case("CLEAN-05", "clean", "plan", _change(PLAN), None, "correct plan"),
        _case("CLEAN-06", "clean", "plan", _change(PLAN, (("steps", 2, "dependencies"), ["s1", "s2"])), None, "shared dependency, no loop"),
        _case("CLEAN-07", "clean", "solution", _solve(), None, "correct solution"),
        _case("CLEAN-08", "clean", "solution", _solve((("values",), {"x": 0, "y": 0}), (("status",), "feasible"), (("objective_value",), 0)), None, "corner point"),
        # Planted mistakes.
        _case("SD-01", "F1", "beam", _change(BEAM, (("result", "value"), 54.0)), "A1", "wrong moment"),
        _case("SD-02", "F1", "cable", _change(CABLE, (("result", "value"), 2.8667)), "A1", "return wire forgotten"),
        _case("SD-03", "F1", "solution", _solve((("objective_value",), 12)), "S5", "wrong objective value"),
        _case("SD-04", "F2", "beam", _change(BEAM, (("inputs", "L"), {"value": 6000, "unit": "mm"})), "A2", "span in mm"),
        _case("SD-05", "F2", "cable", _change(CABLE, (("result", "unit"), "mV")), "A2", "wrong result unit"),
        _case("SD-06", "F3", "beam", _change(BEAM, (("inputs", "w"), _DELETE)), "A3", "load missing"),
        _case("SD-07", "F3", "beam", _change(BEAM, (("inputs", "L", "value"), [6, 6.5])), "A3", "two different spans"),
        _case("SD-08", "F4", "beam", _change(BEAM, (("sources", "L"), 42)), "A4", "source is a number"),
        _case("SD-09", "F5", "beam", _change(BEAM, (("result",), _DELETE)), "A5", "result field missing"),
        _case("SD-10", "F5", "plan", _change(PLAN, (("steps", 1, "acceptance_check"), "")), "P5", "no acceptance check"),
        _case("SD-11", "F6", "beam", _change(BEAM, (("inputs", "L", "value"), -6)), "A6", "negative span"),
        _case("SD-12", "F7", "plan", _change(PLAN, (("steps", 0, "dependencies"), ["s3"])), "P4", "circular plan"),
        _case("SD-13", "F7", "plan", _change(PLAN, (("steps", 1, "dependencies"), ["s9"])), "P3", "unknown step"),
        _case("SD-14", "F7", "plan", _change(PLAN, (("steps", 2, "status"), "verified")), "P6", "done before its dependency"),
        _case("SD-15", "F8", "solution", _solve((("values",), {"x": 3, "y": 2}), (("objective_value",), 13)), "S3", "hard constraint broken"),
        _case("SD-16", "F8", "solution", _solve((("values",), {"x": 3.5, "y": 0}), (("objective_value",), 10.5)), "S2", "bound broken"),
        _case("SD-17", "F9", "solution", _solve((("status",), "infeasible")), "S6", "unproven 'infeasible'"),
        _case("SD-18", "F9", "solution", _solve((("status",), "timeout")), "S6", "timeout"),
        # Tricky (adversarial) cases.
        _case("ADV-01", "F5", "beam", _change(BEAM, (("task_id",), "")), "A5", "empty task_id"),
        _case("ADV-02", "F5", "plan", _change(PLAN, (("plan_id",), "")), "P1", "empty plan_id"),
        _case("ADV-03", "F10", "beam", _change(BEAM, (("inputs", "L", "value"), 10**400)), "A6", "gigantic whole number"),
        _case("ADV-04", "F10", "beam", _change(BEAM, (("inputs", "L", "value"), 1e200)), "A1", "gigantic decimal number"),
        _case("ADV-05", "F5", "solution", _solve(problem=dup), "S1", "two constraints share one id"),
        _case("ADV-06", "F5", "solution", _solve((("values",), {"x": 3, "y": 1, "z": 9})), "S1", "extra unknown variable"),
        _case("ADV-07", "F9", "solution", _solve((("objective_value",), 999), problem=no_objective), "S5", "objective claimed, none defined"),
        _case("ADV-08", "F8", "solution", {"problem": _big_problem(), "solution": {"status": "feasible", "values": {"x": 1e9 + 500}}}, "S3", "limit broken by 500 on a huge number"),
    ]
