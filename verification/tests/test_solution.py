"""Tests for check_solution (linear problems). Synthetic problem only.

Problem, worked by hand:
  maximise 3x + 2y   subject to   x + y <= 4,   x + 3y <= 6,   0 <= x <= 3,   y >= 0
  Corner points: (3,1) -> 11 ; (0,2) -> 4 ; (3,0) -> 9.  Best is x = 3, y = 1, value 11.
"""
import copy

import pytest
from hypothesis import given, strategies as st

from verifier import FAIL, PASS, UNKNOWN, WARNING, check_solution


def good_problem():
    return {
        "problem_id": "SYN-LP-001",
        "variables": {"x": {"lower": 0, "upper": 3}, "y": {"lower": 0, "upper": None}},
        "constraints": [
            {"id": "c1", "coeffs": {"x": 1, "y": 1}, "op": "<=", "rhs": 4, "kind": "hard"},
            {"id": "c2", "coeffs": {"x": 1, "y": 3}, "op": "<=", "rhs": 6, "kind": "hard"},
            {"id": "c3", "coeffs": {"x": 1, "y": 1}, "op": "<=", "rhs": 5, "kind": "soft"},
        ],
        "objective": {"sense": "max", "coeffs": {"x": 3, "y": 2}},
    }


def good_solution():
    return {"status": "optimal", "values": {"x": 3, "y": 1}, "objective_value": 11}


def has(report, check, status=FAIL):
    return any(f["check"] == check and f["status"] == status
               for f in report["findings"])


def test_T_SOL_01_correct_solution_passes():
    report = check_solution(good_problem(), good_solution())
    assert report["status"] == PASS
    assert report["findings"] == []


def test_T_SOL_02_hard_constraint_violation_is_critical():
    sol = good_solution()
    sol["values"] = {"x": 3, "y": 2}          # c1: 3 + 2 = 5 > 4
    sol["objective_value"] = 13
    report = check_solution(good_problem(), sol)
    assert report["status"] == FAIL
    assert has(report, "S3")
    assert "c1" in str(report["findings"])
    assert report["findings"][0]["severity"] == "Critical"


def test_T_SOL_03_bound_violation_is_caught():
    sol = good_solution()
    sol["values"] = {"x": 3.5, "y": 0.5}      # x above its upper bound 3
    sol["objective_value"] = 11.5
    assert has(check_solution(good_problem(), sol), "S2")


def test_T_SOL_04_wrong_objective_value_is_caught():
    sol = good_solution()
    sol["objective_value"] = 12
    assert has(check_solution(good_problem(), sol), "S5")


def test_T_SOL_05_tiny_violation_inside_tolerance_passes():
    sol = good_solution()
    sol["values"] = {"x": 3.0000001, "y": 1}   # 1e-7 over: inside the 1e-6 tolerance
    sol["objective_value"] = 3 * 3.0000001 + 2
    assert check_solution(good_problem(), sol)["status"] == PASS


def test_T_SOL_06_violation_just_outside_tolerance_fails():
    sol = good_solution()
    sol["values"] = {"x": 2.9, "y": 1.101}     # c1: 4.001 > 4 by 1e-3
    sol["objective_value"] = 3 * 2.9 + 2 * 1.101
    assert has(check_solution(good_problem(), sol), "S3")


def test_T_SOL_07_soft_constraint_violation_is_only_a_warning():
    problem = good_problem()
    problem["constraints"][2]["rhs"] = 3        # soft: x + y <= 3, but x + y = 4
    report = check_solution(problem, good_solution())
    assert report["status"] == WARNING
    assert has(report, "S4", WARNING)
    assert not has(report, "S3")


def test_T_SOL_08_equality_constraint_is_checked():
    problem = good_problem()
    problem["constraints"].append(
        {"id": "c4", "coeffs": {"x": 1, "y": -1}, "op": "==", "rhs": 2, "kind": "hard"})
    assert check_solution(problem, good_solution())["status"] == PASS   # 3 - 1 == 2
    sol = good_solution()
    sol["values"] = {"x": 3, "y": 1.5}
    sol["objective_value"] = 12
    assert has(check_solution(problem, sol), "S3")


def test_T_SOL_09_infeasible_claim_is_never_a_pass():
    report = check_solution(good_problem(), {"status": "infeasible"})
    assert report["status"] == UNKNOWN
    assert has(report, "S6", UNKNOWN)
    assert "not independently verified" in str(report["findings"])


@pytest.mark.parametrize("status", ["unknown", "timeout"])
def test_T_SOL_10_unknown_or_timeout_is_never_a_pass(status):
    assert check_solution(good_problem(), {"status": status})["status"] == UNKNOWN


def test_T_SOL_11_unknown_status_word_fails():
    assert has(check_solution(good_problem(), {"status": "maybe"}), "S1")


def test_T_SOL_12_missing_variable_value_fails():
    sol = good_solution()
    del sol["values"]["y"]
    assert has(check_solution(good_problem(), sol), "S1")


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), "3", None, True])
def test_T_SOL_13_invalid_number_fails(bad):
    sol = good_solution()
    sol["values"]["x"] = bad
    assert has(check_solution(good_problem(), sol), "S1")


@pytest.mark.parametrize("bad", [None, "solution", [], 5])
def test_T_SOL_14_solution_must_be_a_dict(bad):
    assert has(check_solution(good_problem(), bad), "S1")


@pytest.mark.parametrize("bad", [None, "problem", {}, {"variables": {"x": {}}}])
def test_T_SOL_15_malformed_problem_fails(bad):
    assert has(check_solution(bad, good_solution()), "S1")


def test_T_SOL_16_constraint_with_unknown_variable_fails():
    problem = good_problem()
    problem["constraints"][0]["coeffs"]["z"] = 1
    assert has(check_solution(problem, good_solution()), "S1")


def test_T_SOL_17_missing_objective_value_is_a_warning():
    sol = good_solution()
    del sol["objective_value"]
    report = check_solution(good_problem(), sol)
    assert report["status"] == UNKNOWN
    assert has(report, "S5", UNKNOWN)


def test_T_SOL_18_problem_without_objective_still_checks_constraints():
    problem = good_problem()
    del problem["objective"]
    sol = {"status": "feasible", "values": {"x": 1, "y": 1}}
    assert check_solution(problem, sol)["status"] == PASS


def test_T_SOL_19_inputs_are_not_changed():
    problem, sol = good_problem(), good_solution()
    before = copy.deepcopy((problem, sol))
    check_solution(problem, sol)
    assert (problem, sol) == before


@given(x=st.floats(0, 3), share=st.floats(0, 1))
def test_T_SOL_PROP_01_any_feasible_point_passes(x, share):
    y_max = min(4 - x, (6 - x) / 3)             # largest y that keeps c1 and c2 true
    y = share * y_max
    sol = {"status": "feasible", "values": {"x": x, "y": y},
           "objective_value": 3 * x + 2 * y}
    assert check_solution(good_problem(), sol)["status"] == PASS


@given(x=st.floats(0, 3), extra=st.floats(0.01, 5))
def test_T_SOL_PROP_02_breaking_c1_by_0_01_or_more_is_always_caught(x, extra):
    y = (4 - x) + extra                          # x + y = 4 + extra > 4
    sol = {"status": "feasible", "values": {"x": x, "y": y},
           "objective_value": 3 * x + 2 * y}
    assert has(check_solution(good_problem(), sol), "S3")
