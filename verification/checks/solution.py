"""S1 to S6: independent check of a solver's proposed solution.

Version 0.1 handles linear problems only (see docs/verification_formats.md).
The checker never runs a solver. It recomputes every constraint itself.

Problem:
  {"problem_id": "...",
   "variables":   {"x": {"lower": 0, "upper": 3}, "y": {"lower": 0, "upper": null}},
   "constraints": [{"id": "c1", "coeffs": {"x": 1, "y": 1}, "op": "<=",
                    "rhs": 4, "kind": "hard"}],
   "objective":   {"sense": "max", "coeffs": {"x": 3, "y": 2}}}      (objective optional)
Solution:
  {"status": "optimal", "values": {"x": 3, "y": 1}, "objective_value": 11}

S1 schema | S2 variable bounds | S3 hard constraints | S4 soft constraints
S5 objective value | S6 status claims
"""
import math

from .common import (ABS_TOL, FAIL, REL_TOL, UNKNOWN, WARNING, finding, is_number,
                     never_crash, summarise)

STATUSES = ("optimal", "feasible", "infeasible", "unknown", "timeout")
HAS_VALUES = ("optimal", "feasible")
OPS = ("<=", ">=", "==")
KINDS = ("hard", "soft")
CONSTRAINT_TOL = 1e-6  # smallest allowed violation
ROUNDING_TOL = 1e-12   # extra room for computer rounding on very big limits


def _tol(reference):
    """Allowed violation: 1e-6, or a tiny rounding allowance for huge limits."""
    return max(CONSTRAINT_TOL, ROUNDING_TOL * abs(reference))


def _check_problem(problem):
    """S1 (problem part): variables, constraints and objective are well formed."""
    if not isinstance(problem, dict):
        return [finding("S1", FAIL, "Medium", "Problem must be a dictionary")]
    variables = problem.get("variables")
    constraints = problem.get("constraints")
    if not isinstance(variables, dict) or not variables:
        return [finding("S1", FAIL, "Medium", "Problem needs a non-empty 'variables' dictionary")]
    if not isinstance(constraints, list):
        return [finding("S1", FAIL, "Medium", "Problem needs a 'constraints' list")]
    out = []
    for name, spec in variables.items():
        if not isinstance(spec, dict):
            out.append(finding("S1", FAIL, "Medium", f"Variable {name!r} must be a dictionary"))
            continue
        for side in ("lower", "upper"):
            bound = spec.get(side)
            if bound is not None and not is_number(bound):
                out.append(finding("S1", FAIL, "Medium",
                                   f"Variable {name!r} has an invalid {side} bound: {bound!r}"))
    seen = set()
    for number, con in enumerate(constraints, start=1):
        out += _check_linear_terms(con, variables, f"Constraint number {number}", needs_rhs=True)
        con_id = con.get("id") if isinstance(con, dict) else None
        if isinstance(con_id, str):
            if con_id in seen:
                out.append(finding("S1", FAIL, "Medium", f"Duplicate constraint id: {con_id!r}"))
            seen.add(con_id)
    objective = problem.get("objective")
    if objective is not None:
        if not isinstance(objective, dict) or objective.get("sense") not in ("min", "max"):
            out.append(finding("S1", FAIL, "Medium", "Objective needs sense 'min' or 'max'"))
        else:
            out += _check_linear_terms(objective, variables, "Objective", needs_rhs=False)
    return out


def _check_linear_terms(item, variables, label, needs_rhs):
    """Shared S1 checks for a constraint or an objective."""
    if not isinstance(item, dict):
        return [finding("S1", FAIL, "Medium", f"{label} must be a dictionary")]
    out = []
    coeffs = item.get("coeffs")
    if not isinstance(coeffs, dict) or not coeffs:
        return [finding("S1", FAIL, "Medium", f"{label} needs a non-empty 'coeffs' dictionary")]
    for var, value in coeffs.items():
        if var not in variables:
            out.append(finding("S1", FAIL, "Medium", f"{label} uses unknown variable {var!r}"))
        if not is_number(value):
            out.append(finding("S1", FAIL, "Medium", f"{label} has a non-numeric coefficient for {var!r}"))
    if needs_rhs:
        if not isinstance(item.get("id"), str) or not item["id"]:
            out.append(finding("S1", FAIL, "Medium", f"{label} needs an 'id'"))
        if item.get("op") not in OPS:
            out.append(finding("S1", FAIL, "Medium", f"{label} needs op '<=', '>=' or '=='"))
        if item.get("kind") not in KINDS:
            out.append(finding("S1", FAIL, "Medium", f"{label} needs kind 'hard' or 'soft'"))
        if not is_number(item.get("rhs")):
            out.append(finding("S1", FAIL, "Medium", f"{label} needs a numeric 'rhs'"))
    return out


def _check_solution_format(problem, solution):
    """S1 (solution part): status is allowed and values are complete numbers."""
    if not isinstance(solution, dict):
        return [finding("S1", FAIL, "Medium", "Solution must be a dictionary")]
    status = solution.get("status")
    if status not in STATUSES:
        return [finding("S1", FAIL, "Medium",
                        f"Solution status {status!r} is not one of {list(STATUSES)}")]
    if status not in HAS_VALUES:
        return []
    values = solution.get("values")
    if not isinstance(values, dict):
        return [finding("S1", FAIL, "Medium", f"Status {status!r} needs a 'values' dictionary")]
    out = [finding("S1", FAIL, "Medium", f"Value given for unknown variable {name!r}")
           for name in values if name not in problem["variables"]]
    for name in problem["variables"]:
        if name not in values:
            out.append(finding("S1", FAIL, "High", f"No value given for variable {name!r}"))
        elif not is_number(values[name]):
            out.append(finding("S1", FAIL, "High",
                               f"Value of {name!r} is not a valid number: {values[name]!r}"))
    return out


def _linear(coeffs, values):
    """Sum of coefficient times value."""
    return sum(c * values[var] for var, c in coeffs.items())


def check_bounds(problem, values):
    """S2: every value must stay inside its lower and upper bound."""
    out = []
    for name, spec in problem["variables"].items():
        value, lower, upper = values[name], spec.get("lower"), spec.get("upper")
        if lower is not None and value < lower - _tol(lower):
            out.append(finding("S2", FAIL, "High", f"Variable {name!r} = {value} is below its lower bound {lower}"))
        if upper is not None and value > upper + _tol(upper):
            out.append(finding("S2", FAIL, "High", f"Variable {name!r} = {value} is above its upper bound {upper}"))
    return out


def _violation(con, values):
    """How much a constraint is violated (0 or less means satisfied)."""
    lhs = _linear(con["coeffs"], values)
    rhs = con["rhs"]
    if con["op"] == "<=":
        return lhs - rhs, lhs
    if con["op"] == ">=":
        return rhs - lhs, lhs
    return abs(lhs - rhs), lhs


def check_constraints(problem, values):
    """S3 (hard) and S4 (soft): recompute every constraint from scratch."""
    out = []
    for con in problem["constraints"]:
        amount, lhs = _violation(con, values)
        if not math.isfinite(lhs):
            out.append(finding("S3", UNKNOWN, "High",
                               f"Constraint {con['id']!r}: numbers too large to check"))
            continue
        if amount <= _tol(con["rhs"]):
            continue
        text = (f"Constraint {con['id']!r} violated: left side {lhs:.6g} {con['op']} "
                f"{con['rhs']} is false (violation {amount:.3g})")
        if con["kind"] == "hard":
            out.append(finding("S3", FAIL, "Critical", text))
        else:
            out.append(finding("S4", WARNING, "Low", "Soft " + text[0].lower() + text[1:]))
    return out


def check_objective(problem, solution, values):
    """S5: recompute the objective and compare with the claimed value."""
    objective = problem.get("objective")
    if objective is None:
        if "objective_value" in solution:
            return [finding("S5", UNKNOWN, "High",
                            "objective_value claimed but the problem has no objective")]
        return []
    if "objective_value" not in solution:
        return [finding("S5", UNKNOWN, "Medium", "No objective_value given: objective not checked")]
    claimed = solution["objective_value"]
    if not is_number(claimed):
        return [finding("S5", FAIL, "High", f"objective_value is not a number: {claimed!r}")]
    expected = _linear(objective["coeffs"], values)
    if not math.isfinite(expected):
        return [finding("S5", UNKNOWN, "High", "Objective is too large to recompute")]
    if math.isclose(claimed, expected, rel_tol=REL_TOL, abs_tol=ABS_TOL):
        return []
    return [finding("S5", FAIL, "Critical",
                    f"objective_value {claimed} differs from recomputed value "
                    f"{expected:.6g} (tolerance {REL_TOL:.1%})")]


@never_crash
def check_solution(problem, solution):
    """Run all solution checks and return a report."""
    findings = _check_problem(problem)
    if findings:
        findings.append(finding("S6", UNKNOWN, "High", "Deeper checks skipped: problem format is invalid"))
        return summarise(findings)
    findings = _check_solution_format(problem, solution)
    if findings:
        findings.append(finding("S6", UNKNOWN, "High", "Deeper checks skipped: solution format is invalid"))
        return summarise(findings)

    status = solution["status"]
    if status == "infeasible":
        return summarise([finding("S6", UNKNOWN, "Medium",
                                  "Solver says 'infeasible': not independently verified, needs review")])
    if status in ("unknown", "timeout"):
        return summarise([finding("S6", UNKNOWN, "Medium",
                                  f"Solver status is {status!r}: no solution to verify")])

    values = solution["values"]
    findings += check_bounds(problem, values)
    findings += check_constraints(problem, values)
    findings += check_objective(problem, solution, values)
    return summarise(findings)
