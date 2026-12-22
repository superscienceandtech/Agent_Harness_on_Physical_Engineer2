"""
Independent verifier for a simply supported beam result (synthetic example).

The agent's result is a plain dictionary. The verifier never trusts the
agent's number: it recomputes the answer with a different method (SymPy,
from equilibrium) and also checks format, missing inputs, units, conflicts,
sources and physical limits.

Check IDs follow docs/verification_strategy.md section 3:
A1 arithmetic | A2 units | A3 missing/conflicting inputs
A4 traceability | A5 output format | A6 validity limits
"""
import math

import sympy as sp

PASS, FAIL, WARNING = "PASS", "FAIL", "WARNING"

REL_TOL = 1e-3  # 0.1 percent for engineering results (team recommendation)
ABS_TOL = 1e-9  # only matters when the expected answer is exactly 0

REQUIRED_FIELDS = ["task_id", "inputs", "result", "sources"]
EXPECTED_INPUT_UNITS = {"w": "kN/m", "L": "m"}  # load and span
EXPECTED_RESULT_UNIT = "kN*m"                   # maximum bending moment

# --- Independent method: derive the maximum moment from equilibrium --------
_x, _w, _L = sp.symbols("x w L", positive=True)
_reaction = _w * _L / 2                          # support reaction
_moment = _reaction * _x - _w * _x**2 / 2        # bending moment at x
_x_peak = sp.solve(sp.diff(_moment, _x), _x)[0]  # where the moment peaks
_m_max = sp.lambdify((_w, _L), _moment.subs(_x, _x_peak))


def independent_max_moment(w, length):
    """Maximum bending moment (kN*m), computed without the agent's formula."""
    return float(_m_max(w, length))


def finding(check, status, severity, message):
    """One finding record."""
    return {"check": check, "status": status,
            "severity": severity, "message": message}


def _is_number(value):
    """True for real, finite numbers (booleans do not count)."""
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def check_schema(res):
    """A5: the result must be a dict with all required fields."""
    if not isinstance(res, dict):
        return [finding("A5", FAIL, "Medium", "Result must be a dictionary")]
    return [finding("A5", FAIL, "Medium", f"Missing required field: {name}")
            for name in REQUIRED_FIELDS if name not in res]


def check_inputs(inputs):
    """A3: inputs must exist, be numeric and not conflict with each other."""
    out = []
    for name in EXPECTED_INPUT_UNITS:
        item = inputs.get(name) if isinstance(inputs, dict) else None
        value = item.get("value") if isinstance(item, dict) else None
        if value is None:
            out.append(finding("A3", FAIL, "High",
                               f"Input '{name}' is missing (not guessed)"))
        elif isinstance(value, list):
            out.append(finding("A3", WARNING, "High",
                               f"Input '{name}' has conflicting values {value}"))
        elif not _is_number(value):
            out.append(finding("A3", FAIL, "High",
                               f"Input '{name}' is not a valid number: {value!r}"))
    return out


def check_units(res):
    """A2: every number must carry exactly the expected unit."""
    out = []
    inputs = res["inputs"] if isinstance(res["inputs"], dict) else {}
    for name, expected in EXPECTED_INPUT_UNITS.items():
        item = inputs.get(name)
        if not isinstance(item, dict) or item.get("value") is None:
            continue  # already reported as missing by check_inputs
        unit = item.get("unit")
        if unit != expected:
            out.append(finding("A2", FAIL, "High",
                               f"Input '{name}' has unit {unit!r}, expected {expected!r}"))
    result = res["result"] if isinstance(res["result"], dict) else {}
    if result.get("unit") != EXPECTED_RESULT_UNIT:
        out.append(finding("A2", FAIL, "High",
                           f"Result has unit {result.get('unit')!r}, "
                           f"expected {EXPECTED_RESULT_UNIT!r}"))
    return out


def check_sources(res):
    """A4: every input must point to a source."""
    sources = res["sources"] if isinstance(res["sources"], dict) else {}
    return [finding("A4", WARNING, "Medium", f"Input '{name}' has no source")
            for name in EXPECTED_INPUT_UNITS
            if not isinstance(sources.get(name), str) or not sources[name].strip()]


def check_limits(w, length):
    """A6: values must make physical sense."""
    out = []
    if length <= 0:
        out.append(finding("A6", FAIL, "Medium", "Span L must be greater than 0"))
    if w < 0:
        out.append(finding("A6", FAIL, "Medium", "Load w must not be negative"))
    return out


def check_arithmetic(w, length, claimed):
    """A1: compare the agent's value with the independent recomputation."""
    if not _is_number(claimed):
        return [finding("A1", FAIL, "High", f"Result value is not a number: {claimed!r}")]
    expected = independent_max_moment(w, length)
    if math.isclose(claimed, expected, rel_tol=REL_TOL, abs_tol=ABS_TOL):
        return []
    return [finding("A1", FAIL, "Critical",
                    f"Result {claimed} differs from independent value "
                    f"{expected:.6g} (tolerance {REL_TOL:.1%})")]


def summarise(findings):
    """Overall status. Missing evidence is never turned into a PASS."""
    statuses = {f["status"] for f in findings}
    overall = FAIL if FAIL in statuses else WARNING if WARNING in statuses else PASS
    return {"status": overall, "findings": findings, "checker_version": "0.1"}


def verify(res):
    """Run all checks on one agent result and return a report."""
    findings = check_schema(res)
    if findings:  # cannot check deeper safely
        findings.append(finding("A6", WARNING, "High",
                                "Deeper checks skipped: result format is invalid"))
        return summarise(findings)

    findings += check_inputs(res["inputs"])
    findings += check_units(res)
    findings += check_sources(res)

    # Only recompute when inputs are present, numeric, unambiguous, correct units.
    blocking = [f for f in findings if f["check"] in ("A2", "A3")]
    if blocking:
        findings.append(finding("A1", WARNING, "High",
                                "Arithmetic not checked: fix inputs/units first"))
        return summarise(findings)

    w = res["inputs"]["w"]["value"]
    length = res["inputs"]["L"]["value"]
    limit_findings = check_limits(w, length)
    findings += limit_findings
    if not limit_findings:
        findings += check_arithmetic(w, length, res["result"].get("value"))
    return summarise(findings)
