"""Runs all checks, in order, for any Spec."""
from .arithmetic import check_arithmetic
from .common import FAIL, UNKNOWN, WARNING, finding, never_crash, summarise
from .inputs import check_inputs
from .schema import check_schema
from .sources import check_sources
from .units import check_units


@never_crash
def verify(res, spec):
    """Run all checks on one agent result and return a report."""
    findings = check_schema(res, spec.required_fields)
    if findings:  # cannot check deeper safely
        findings.append(finding("A6", WARNING, "High",
                                "Deeper checks skipped: result format is invalid"))
        return summarise(findings)

    task_id = res["task_id"]
    if not isinstance(task_id, str) or not task_id.strip():
        findings.append(finding("A5", FAIL, "Medium", "task_id must be a non-empty text"))
    findings += check_inputs(res["inputs"], spec)
    findings += check_units(res, spec)
    findings += check_sources(res, spec)

    # Only recompute when inputs are present, numeric, unambiguous, correct units.
    blocking = [f for f in findings if f["check"] in ("A2", "A3")]
    if blocking:
        findings.append(finding("A1", UNKNOWN, "High",
                                "Arithmetic not checked: fix inputs/units first"))
        return summarise(findings)

    values = {name: res["inputs"][name]["value"] for name in spec.input_units}
    limit_findings = spec.limits_fn(values)
    findings += limit_findings
    if not limit_findings:
        findings += check_arithmetic(values, res["result"].get("value"), spec)
    return summarise(findings)
