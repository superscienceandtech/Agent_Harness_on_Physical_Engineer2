"""Shared building blocks used by every check."""
import math

PASS, FAIL, WARNING = "PASS", "FAIL", "WARNING"

REL_TOL = 1e-3  # 0.1 percent for engineering results (team recommendation)
ABS_TOL = 1e-9  # only matters when the expected answer is exactly 0
CHECKER_VERSION = "0.1"


def finding(check, status, severity, message):
    """One finding record."""
    return {"check": check, "status": status,
            "severity": severity, "message": message}


def is_number(value):
    """True for real, finite numbers (booleans do not count)."""
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def summarise(findings):
    """Overall status. Missing evidence is never turned into a PASS."""
    statuses = {f["status"] for f in findings}
    overall = FAIL if FAIL in statuses else WARNING if WARNING in statuses else PASS
    return {"status": overall, "findings": findings,
            "checker_version": CHECKER_VERSION}
