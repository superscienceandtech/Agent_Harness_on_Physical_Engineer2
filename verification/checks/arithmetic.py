"""A1: compare the agent's number with an independent recomputation."""
import math

from .common import ABS_TOL, FAIL, REL_TOL, UNKNOWN, finding, is_number


def check_arithmetic(values, claimed, spec):
    """values = the input numbers, e.g. {"w": 10, "L": 6}."""
    if not is_number(claimed):
        return [finding("A1", FAIL, "High", f"Result value is not a number: {claimed!r}")]
    try:
        expected = spec.independent_fn(values)
    except OverflowError:
        expected = math.inf
    if not math.isfinite(expected):
        return [finding("A1", UNKNOWN, "High",
                        "Numbers are too large to recompute: not checked")]
    if math.isclose(claimed, expected, rel_tol=REL_TOL, abs_tol=ABS_TOL):
        return []
    return [finding("A1", FAIL, "Critical",
                    f"Result {claimed} differs from independent value "
                    f"{expected:.6g} (tolerance {REL_TOL:.1%})")]
