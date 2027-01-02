"""One or more tests for each risk in docs/risk_matrix.md. Synthetic data only."""
import copy

import pytest

from checks.common import never_crash
from report import make_report
from verifier import (FAIL, PASS, UNKNOWN, check_deliverable, check_plan,
                      check_solution, verify)

BEAM = {"task_id": "SYN-BEAM-001",
        "inputs": {"w": {"value": 10, "unit": "kN/m"}, "L": {"value": 6, "unit": "m"}},
        "result": {"value": 45.0, "unit": "kN*m"},
        "sources": {"w": "s1", "L": "s2"}}


def beam(path, value):
    data = copy.deepcopy(BEAM)
    target = data
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return data


def write(tmp_path, content):
    path = tmp_path / "out.json"
    path.write_bytes(content)
    return path


def test_T_RISK_01_missing_deliverable_fails(tmp_path):
    assert check_deliverable(tmp_path / "nothing.json")["status"] == FAIL


def test_T_RISK_02_empty_deliverable_fails(tmp_path):
    assert check_deliverable(write(tmp_path, b""))["status"] == FAIL


@pytest.mark.parametrize("content", [b"{", b"45 kN*m", b"\xff\xfe", b'{"a": NaN}'])
def test_T_RISK_03_malformed_file_fails(tmp_path, content):
    assert check_deliverable(write(tmp_path, content))["status"] == FAIL


def test_T_RISK_04_repeated_key_is_a_contradiction(tmp_path):
    report = check_deliverable(write(tmp_path, b'{"value": 45, "value": 54}'))
    assert report["status"] == FAIL


def test_T_RISK_05_good_file_passes(tmp_path):
    assert check_deliverable(write(tmp_path, b'{"value": 45}'))["status"] == PASS


def test_T_RISK_06_parser_failure_is_unknown(tmp_path):
    deep = b"[" * 200_000 + b"]" * 200_000
    assert check_deliverable(write(tmp_path, deep))["status"] == UNKNOWN


def test_T_RISK_07_too_large_file_is_unknown(tmp_path):
    assert check_deliverable(write(tmp_path, b" " * 5_000_001))["status"] == UNKNOWN


def test_T_RISK_08_checker_failure_is_unknown_not_pass():
    @never_crash
    def broken():
        raise TimeoutError("simulated")

    assert broken()["status"] == UNKNOWN


@pytest.mark.parametrize("status", ["infeasible", "unknown", "timeout"])
def test_T_RISK_09_unproven_solver_status_is_unknown(status):
    problem = {"variables": {"x": {"lower": 0}}, "constraints": []}
    assert check_solution(problem, {"status": status})["status"] == UNKNOWN


def test_T_RISK_10_contradictory_inputs_are_never_pass():
    assert verify(beam(("inputs", "L", "value"), [6, 7]))["status"] == UNKNOWN


def test_T_RISK_11_unit_mismatch_fails():
    assert verify(beam(("inputs", "L", "unit"), "mm"))["status"] == FAIL


def test_T_RISK_12_absent_evidence_is_never_pass():
    assert verify(beam(("sources",), {}))["status"] != PASS


@pytest.mark.parametrize("huge", [10**400, 1e200])
def test_T_RISK_13_huge_numbers_do_not_crash_or_pass(huge):
    assert verify(beam(("inputs", "L", "value"), huge))["status"] in (FAIL, UNKNOWN)


def test_T_RISK_14_report_counts_unknown():
    data = beam(("inputs", "L", "value"), 1e200)
    assert make_report("result", data, verify(data))["finding_counts"]["UNKNOWN"] == 1


def test_T_RISK_15_empty_ids_fail():
    assert verify(beam(("task_id",), " "))["status"] == FAIL
    plan = {"plan_id": "", "goal": "g", "steps": [
        {"id": "s1", "dependencies": [], "expected_output": "o", "acceptance_check": "c"}]}
    assert check_plan(plan)["status"] == FAIL
