"""Run every seeded case and write the QA report.

Use from the verification folder:  python3 -m qa.run_qa
Writes docs/qa_report.md and docs/qa_results.json
"""
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

from report import input_hash, make_report
from verifier import check_plan, check_solution, verify, verify_cable

from .cases import all_cases

DOCS = Path(__file__).resolve().parent.parent / "docs"
RUNNERS = {
    "beam": ("result", verify),
    "cable": ("result", verify_cable),
    "plan": ("plan", check_plan),
    "solution": ("solution", lambda d: check_solution(d["problem"], d["solution"])),
}


def run_case(case):
    """Run one case. outcome: OK, MISSED, FALSE_ALARM or CRASH."""
    kind, checker = RUNNERS[case["kind"]]
    row = {key: case[key] for key in ("id", "category", "kind", "expect", "note")}
    try:
        checked = checker(case["data"])
        record = make_report(kind, case["data"], checked)
    except Exception as error:  # a crash is a QA failure we must record
        row.update(outcome="CRASH", got=type(error).__name__,
                   input_hash=input_hash(case["data"]))
        return row
    fired = sorted({f["check"] for f in checked["findings"]})
    if case["expect"] is None:
        outcome = "OK" if checked["status"] == "PASS" else "FALSE_ALARM"
    else:
        caught = checked["status"] != "PASS" and case["expect"] in fired
        outcome = "OK" if caught else "MISSED"
    row.update(outcome=outcome, got=f"{checked['status']} {','.join(fired)}".strip(),
               run_id=record["run_id"], input_hash=record["input_hash"],
               checker_version=record["checker_version"])
    return row


def summarise(rows):
    clean = [r for r in rows if r["expect"] is None]
    planted = [r for r in rows if r["id"].startswith("SD-")]
    tricky = [r for r in rows if r["id"].startswith("ADV-")]

    def ok(group):
        return sum(r["outcome"] == "OK" for r in group)

    return {"total": len(rows),
            "planted": len(planted), "planted_caught": ok(planted),
            "tricky": len(tricky), "tricky_caught": ok(tricky),
            "clean": len(clean), "false_alarms": len(clean) - ok(clean),
            "crashes": sum(r["outcome"] == "CRASH" for r in rows)}


def markdown(rows, s, when):
    lines = [
        "# First QA results and failure report",
        "",
        "Owner: Riana (Research & Verification). Milestone: 26 Dec 2026.",
        f"Run: {when}. Python {platform.python_version()}.",
        "",
        "## Summary",
        "",
        "| Measure | Result |",
        "|---|---|",
        f"| Planted mistakes caught | {s['planted_caught']} of {s['planted']} |",
        f"| Tricky cases handled | {s['tricky_caught']} of {s['tricky']} |",
        f"| False alarms on correct answers | {s['false_alarms']} of {s['clean']} |",
        f"| Crashes | {s['crashes']} |",
        "",
        "## Open failures",
        "",
        "| Case | Type | What we tried | Expected check | What happened |",
        "|---|---|---|---|---|",
    ]
    lines += [f"| {r['id']} | {r['category']} | {r['note']} | {r['expect']} | "
              f"{r['outcome']}: {r['got']} |" for r in rows if r["outcome"] != "OK"]
    lines += [
        "",
        "Severity and planned action (fixes are planned for 27 to 29 Dec):",
        "",
        "| Cases | Severity | Planned action |",
        "|---|---|---|",
        "| ADV-03, ADV-04 | High | Catch overflow and report a finding instead of crashing |",
        "| ADV-07 | High | Warn when an objective value is claimed but no objective exists |",
        "| ADV-08 | High | Decide a tolerance rule for very large limits (needs team lead) |",
        "| ADV-01, ADV-02, ADV-05, ADV-06 | Medium | Require non-empty ids, unique constraint ids, no unknown variables |",
        "",
        "## All cases",
        "",
        "| Case | Type | Checker | Description | Outcome |",
        "|---|---|---|---|---|",
    ]
    lines += [f"| {r['id']} | {r['category']} | {r['kind']} | {r['note']} | {r['outcome']} |"
              for r in rows]
    lines += [
        "",
        "Run IDs and input hashes for each case are in `docs/qa_results.json`.",
        "",
        "## Limits of these results",
        "",
        "- Synthetic data only. No runtime, planner or solver output from the team was tested.",
        "- The cases were written by the same owner as the checker, so blind spots are possible.",
        "- ADV cases were added after probing the checker for weak points.",
        "- Plan, solution and report formats are still drafts.",
        "- These are educational checks, not certified engineering review.",
        "",
        "## Reproduce",
        "",
        "From `verification/`: `python3 -m qa.run_qa` and `pytest -q`.",
        "",
    ]
    return "\n".join(lines)


def main():
    rows = [run_case(case) for case in all_cases()]
    summary = summarise(rows)
    when = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (DOCS / "qa_report.md").write_text(markdown(rows, summary, when), encoding="utf-8")
    (DOCS / "qa_results.json").write_text(
        json.dumps({"run_utc": when, "summary": summary, "cases": rows}, indent=2) + "\n",
        encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
