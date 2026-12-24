"""Tests for the JSON report: run id, input hash, checker version, timestamp."""
import json
import re
from datetime import datetime, timezone

from report import input_hash, make_report, write_report
from verifier import check_plan, verify


def beam_good():
    return {"task_id": "SYN-BEAM-001",
            "inputs": {"w": {"value": 10, "unit": "kN/m"}, "L": {"value": 6, "unit": "m"}},
            "result": {"value": 45.0, "unit": "kN*m"},
            "sources": {"w": "s1", "L": "s2"}}


def test_T_REP_01_report_has_all_required_fields():
    res = beam_good()
    rep = make_report("result", res, verify(res))
    for key in ("run_id", "input_hash", "checker_version", "timestamp_utc",
                "kind", "status", "findings", "finding_counts"):
        assert key in rep
    assert rep["kind"] == "result"
    assert rep["status"] == "PASS"
    assert rep["checker_version"] == verify(res)["checker_version"]


def test_T_REP_02_run_ids_are_unique():
    res = beam_good()
    ids = {make_report("result", res, verify(res))["run_id"] for _ in range(50)}
    assert len(ids) == 50


def test_T_REP_03_same_input_same_hash_even_if_key_order_differs():
    a = {"x": 1, "y": {"b": 2, "a": 3}}
    b = {"y": {"a": 3, "b": 2}, "x": 1}
    assert input_hash(a) == input_hash(b)
    assert input_hash(a).startswith("sha256:")


def test_T_REP_04_changed_input_changes_the_hash():
    res = beam_good()
    other = beam_good()
    other["inputs"]["L"]["value"] = 7
    assert input_hash(res) != input_hash(other)


def test_T_REP_05_timestamp_is_utc_iso_format():
    res = beam_good()
    rep = make_report("result", res, verify(res))
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", rep["timestamp_utc"])


def test_T_REP_06_given_run_id_and_time_make_a_repeatable_report():
    res = beam_good()
    when = datetime(2026, 12, 23, 10, 0, 0, tzinfo=timezone.utc)
    a = make_report("result", res, verify(res), run_id="RUN-1", now=when)
    b = make_report("result", res, verify(res), run_id="RUN-1", now=when)
    assert a == b
    assert a["timestamp_utc"] == "2026-12-23T10:00:00Z"


def test_T_REP_07_counts_match_the_findings():
    bad = beam_good()
    bad["inputs"]["L"] = {"value": 6000, "unit": "mm"}
    del bad["sources"]["w"]
    rep = make_report("result", bad, verify(bad))
    assert rep["status"] == "FAIL"
    assert rep["finding_counts"]["FAIL"] == sum(f["status"] == "FAIL" for f in rep["findings"])
    assert rep["finding_counts"]["WARNING"] == sum(f["status"] == "WARNING" for f in rep["findings"])
    assert rep["finding_counts"]["FAIL"] >= 1


def test_T_REP_08_report_can_be_saved_and_read_back(tmp_path):
    plan = {"plan_id": "P", "goal": "g", "steps": []}
    rep = make_report("plan", plan, check_plan(plan))
    path = write_report(rep, tmp_path / "report.json")
    assert json.loads(open(path, encoding="utf-8").read()) == rep


def test_T_REP_09_strange_input_does_not_crash_the_hash():
    assert input_hash({"a": float("nan")}).startswith("sha256:")
    assert input_hash({1: "a", "b": 2}).startswith("sha256:")   # mixed key types
    assert input_hash(object()).startswith("sha256:")
