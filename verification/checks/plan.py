"""P1 to P6: checks for a plan (steps and dependencies).

Plan format (draft v0.1, see docs/verification_formats.md):
  {"plan_id": "...", "goal": "...",
   "steps": [{"id": "s1", "dependencies": [], "expected_output": "...",
              "acceptance_check": "...", "status": "pending"}]}

P1 schema | P2 duplicate ids | P3 missing dependencies | P4 circular dependencies
P5 expected output and acceptance check present | P6 step status consistency
"""
from .common import FAIL, UNKNOWN, finding, never_crash, summarise

REQUIRED_PLAN_FIELDS = ("plan_id", "goal", "steps")
ALLOWED_STATUS = ("pending", "running", "blocked", "failed", "verified", "complete")
DONE_STATUS = ("verified", "complete")


def _text(value):
    """True for a non-empty string."""
    return isinstance(value, str) and value.strip() != ""


def check_structure(plan):
    """P1: plan is a dict, has the required fields, steps are well formed."""
    if not isinstance(plan, dict):
        return [finding("P1", FAIL, "Medium", "Plan must be a dictionary")]
    out = [finding("P1", FAIL, "Medium", f"Missing required field: {name}")
           for name in REQUIRED_PLAN_FIELDS if name not in plan]
    if out:
        return out
    if not _text(plan["plan_id"]):
        out.append(finding("P1", FAIL, "Medium", "plan_id must be a non-empty text"))
    if not _text(plan["goal"]):
        out.append(finding("P1", FAIL, "Medium", "Plan goal must be a non-empty text"))
    steps = plan["steps"]
    if not isinstance(steps, list) or not steps:
        out.append(finding("P1", FAIL, "High", "Plan must have at least one step"))
        return out
    for number, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            out.append(finding("P1", FAIL, "Medium", f"Step number {number} must be a dictionary"))
            continue
        if not _text(step.get("id")):
            out.append(finding("P1", FAIL, "Medium", f"Step number {number} has no id"))
        deps = step.get("dependencies")
        if not isinstance(deps, list) or not all(_text(d) for d in deps):
            out.append(finding("P1", FAIL, "Medium",
                               f"Step {step.get('id')!r}: dependencies must be a list of step ids"))
    return out


def check_duplicates(steps):
    """P2: every step id must be unique."""
    seen, out = set(), []
    for step in steps:
        if step["id"] in seen:
            out.append(finding("P2", FAIL, "High", f"Duplicate step id: {step['id']!r}"))
        seen.add(step["id"])
    return out


def check_dependencies(steps):
    """P3: every dependency must name a step that exists."""
    ids = {step["id"] for step in steps}
    return [finding("P3", FAIL, "High",
                    f"Step {step['id']!r} depends on unknown step {dep!r}")
            for step in steps for dep in step["dependencies"] if dep not in ids]


def find_cycle(deps):
    """deps = {step: [steps it waits for]}. Returns one cycle as a list, or None.

    Walks the graph without recursion. A step that is 'open' is on the path
    we are walking now; reaching an open step again means we found a loop.
    """
    state = {}  # step -> "open" (on current path) or "done"
    for start in deps:
        if start in state:
            continue
        path, iters = [start], [iter(deps[start])]
        state[start] = "open"
        while path:
            try:
                nxt = next(iters[-1])
            except StopIteration:
                state[path.pop()] = "done"
                iters.pop()
                continue
            if nxt not in deps:
                continue  # unknown id, already reported by P3
            if state.get(nxt) == "open":
                return path[path.index(nxt):] + [nxt]
            if nxt not in state:
                state[nxt] = "open"
                path.append(nxt)
                iters.append(iter(deps[nxt]))
    return None


def check_cycles(steps):
    """P4: dependencies must not form a loop (self-dependency is a loop)."""
    deps = {step["id"]: step["dependencies"] for step in steps}
    cycle = find_cycle(deps)
    if cycle is None:
        return []
    return [finding("P4", FAIL, "Critical",
                    "Circular dependency (each step waits for the next): "
                    + " -> ".join(cycle))]


def check_acceptance(steps):
    """P5: every step must say what it produces and how it is accepted."""
    out = []
    for step in steps:
        for field in ("expected_output", "acceptance_check"):
            if not _text(step.get(field)):
                out.append(finding("P5", FAIL, "Medium",
                                   f"Step {step['id']!r} has no {field}"))
    return out


def check_states(steps):
    """P6: status must be allowed, and a done step needs done dependencies."""
    status_of = {step["id"]: step.get("status", "pending") for step in steps}
    out = []
    for step in steps:
        status = status_of[step["id"]]
        if status not in ALLOWED_STATUS:
            out.append(finding("P6", FAIL, "Medium",
                               f"Step {step['id']!r} has invalid status {status!r}"))
        elif status in DONE_STATUS:
            for dep in step["dependencies"]:
                if status_of.get(dep, "pending") not in DONE_STATUS:
                    out.append(finding("P6", FAIL, "High",
                                       f"Step {step['id']!r} is {status} but its dependency "
                                       f"{dep!r} is not done"))
    return out


@never_crash
def check_plan(plan):
    """Run all plan checks and return a report."""
    findings = check_structure(plan)
    if findings:  # cannot check deeper safely
        findings.append(finding("P4", UNKNOWN, "High",
                                "Deeper checks skipped: plan format is invalid"))
        return summarise(findings)
    steps = plan["steps"]
    findings += check_duplicates(steps)
    findings += check_dependencies(steps)
    findings += check_cycles(steps)
    findings += check_acceptance(steps)
    findings += check_states(steps)
    return summarise(findings)
