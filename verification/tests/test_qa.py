"""Tests for the seeded-defect QA run."""
from qa.cases import all_cases
from qa.run_qa import run_case, summarise

# Open failures listed in docs/qa_report.md. Remove an id here once it is fixed.
KNOWN_OPEN = {f"ADV-0{n}" for n in range(1, 9)}

ROWS = [run_case(case) for case in all_cases()]


def test_T_QA_01_case_ids_are_unique():
    ids = [row["id"] for row in ROWS]
    assert len(ids) == len(set(ids))


def test_T_QA_02_every_planted_mistake_is_caught():
    assert [r["id"] for r in ROWS if r["id"].startswith("SD-") and r["outcome"] != "OK"] == []


def test_T_QA_03_no_false_alarms_on_correct_answers():
    assert summarise(ROWS)["false_alarms"] == 0


def test_T_QA_04_open_failures_match_the_report():
    assert {r["id"] for r in ROWS if r["outcome"] != "OK"} == KNOWN_OPEN
