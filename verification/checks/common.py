"""Shared building blocks used by every check."""
import functools
import math

PASS, FAIL, WARNING = "PASS", "FAIL", "WARNING"
UNKNOWN = "UNKNOWN"  # the checker could not decide. Never the same as PASS.

REL_TOL = 1e-3  # 0.1 percent for engineering results (team recommendation)
ABS_TOL = 1e-9  # only matters when the expected answer is exactly 0
CHECKER_VERSION = "0.3"


def finding(check, status, severity, message):
    """One finding record."""
    return {"check": check, "status": status,
            "severity": severity, "message": message}


def is_number(value):
    """True for real, finite numbers (booleans do not count)."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:  # whole number too large to calculate with
        return False


def never_crash(checker):
    """If the checker itself breaks, answer UNKNOWN. Never crash, never PASS."""
    @functools.wraps(checker)
    def safe(*args, **kwargs):
        try:
            return checker(*args, **kwargs)
        except Exception as error:  # deliberate: any checker failure
            return summarise([finding(
                "X0", UNKNOWN, "High",
                f"Checker could not finish ({type(error).__name__}): needs review")])
    return safe


def summarise(findings):
    """Overall status. Missing evidence is never turned into a PASS."""
    statuses = {f["status"] for f in findings}
    overall = next((s for s in (FAIL, UNKNOWN, WARNING) if s in statuses), PASS)
    return {"status": overall, "findings": findings,
            "checker_version": CHECKER_VERSION}
