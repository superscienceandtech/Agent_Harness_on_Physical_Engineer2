"""Machine-readable JSON report for one verification run.

Every report carries: run_id, input_hash, checker_version, timestamp.
Use make_report() to wrap the result of verify / check_plan / check_solution,
and write_report() to save it as a JSON file.
"""
import hashlib
import json
import uuid
from datetime import datetime, timezone

REPORT_VERSION = "1.0"


def canonical_json(obj):
    """Same data always gives the same text (keys sorted, no extra spaces)."""
    try:
        return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=repr)
    except TypeError:  # for example keys of mixed types
        return repr(obj)


def input_hash(obj):
    """SHA-256 fingerprint of the checked input."""
    digest = hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()
    return "sha256:" + digest


def make_report(kind, payload, check_report, run_id=None, now=None):
    """kind = 'result', 'plan' or 'solution'. payload = what was checked.

    For a solution, payload is {"problem": ..., "solution": ...}.
    run_id and now can be given for repeatable tests.
    """
    when = now or datetime.now(timezone.utc)
    findings = check_report["findings"]
    return {
        "report_version": REPORT_VERSION,
        "run_id": run_id or str(uuid.uuid4()),
        "kind": kind,
        "timestamp_utc": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "checker_version": check_report["checker_version"],
        "input_hash": input_hash(payload),
        "status": check_report["status"],
        "finding_counts": {
            "FAIL": sum(f["status"] == "FAIL" for f in findings),
            "WARNING": sum(f["status"] == "WARNING" for f in findings),
            "UNKNOWN": sum(f["status"] == "UNKNOWN" for f in findings),
        },
        "findings": findings,
    }


def write_report(report, path):
    """Save the report as pretty JSON and return the path."""
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return path
