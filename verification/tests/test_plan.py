"""Tests for check_plan: schema, duplicates, missing dependencies, cycles,
acceptance checks and step status. Synthetic plans only."""

import pytest
from hypothesis import given, strategies as st

from verifier import FAIL, PASS, check_plan


def step(step_id, deps=(), status="pending"):
    """One well-formed step."""
    return {"id": step_id, "dependencies": list(deps),
            "expected_output": f"output of {step_id}",
            "acceptance_check": f"check of {step_id}", "status": status}


def good_plan():
    """s1 -> s2 -> s3 -> s4, a straight line. Tests copy it and break one thing."""
    return {"plan_id": "SYN-PLAN-001", "goal": "Verify a beam moment",
            "steps": [step("s1"), step("s2", ["s1"]),
                      step("s3", ["s2"]), step("s4", ["s3"])]}


def has(report, check, status=FAIL):
    return any(f["check"] == check and f["status"] == status
               for f in report["findings"])


def test_T_PLAN_01_good_plan_passes():
    report = check_plan(good_plan())
    assert report["status"] == PASS
    assert report["findings"] == []


@pytest.mark.parametrize("bad", [None, "plan", [], 5])
def test_T_PLAN_02_plan_must_be_a_dict(bad):
    assert has(check_plan(bad), "P1")


@pytest.mark.parametrize("field", ["plan_id", "goal", "steps"])
def test_T_PLAN_03_missing_field_is_reported(field):
    plan = good_plan()
    del plan[field]
    assert has(check_plan(plan), "P1")


def test_T_PLAN_04_empty_steps_fail():
    plan = good_plan()
    plan["steps"] = []
    assert has(check_plan(plan), "P1")


def test_T_PLAN_05_step_must_be_a_dict_and_have_an_id():
    plan = good_plan()
    plan["steps"][1] = "not a step"
    plan["steps"][2].pop("id")
    report = check_plan(plan)
    assert report["status"] == FAIL
    assert has(report, "P1")


def test_T_PLAN_06_duplicate_step_id_fails():
    plan = good_plan()
    plan["steps"][2]["id"] = "s1"
    assert has(check_plan(plan), "P2")


def test_T_PLAN_07_unknown_dependency_fails():
    plan = good_plan()
    plan["steps"][1]["dependencies"] = ["s9"]
    report = check_plan(plan)
    assert has(report, "P3")
    assert "s9" in str(report["findings"])


def test_T_PLAN_08_self_dependency_is_a_cycle():
    plan = good_plan()
    plan["steps"][0]["dependencies"] = ["s1"]
    assert has(check_plan(plan), "P4")


def test_T_PLAN_09_two_step_cycle_is_caught_and_shown():
    plan = good_plan()
    plan["steps"][0]["dependencies"] = ["s2"]   # s1 waits for s2, s2 waits for s1
    report = check_plan(plan)
    assert report["status"] == FAIL
    assert has(report, "P4")
    assert "s1 -> s2 -> s1" in str(report["findings"])
    assert report["findings"][0]["severity"] == "Critical"


def test_T_PLAN_10_long_cycle_is_caught():
    plan = good_plan()
    plan["steps"][0]["dependencies"] = ["s4"]   # s1 -> s4 -> s3 -> s2 -> s1
    assert has(check_plan(plan), "P4")


def test_T_PLAN_11_shared_dependency_is_not_a_cycle():
    plan = {"plan_id": "SYN-PLAN-002", "goal": "Diamond shape",
            "steps": [step("a"), step("b", ["a"]), step("c", ["a"]),
                      step("d", ["b", "c"])]}
    assert check_plan(plan)["status"] == PASS


def test_T_PLAN_12_missing_acceptance_check_fails():
    plan = good_plan()
    del plan["steps"][1]["acceptance_check"]
    assert has(check_plan(plan), "P5")


def test_T_PLAN_13_empty_expected_output_fails():
    plan = good_plan()
    plan["steps"][2]["expected_output"] = "   "
    assert has(check_plan(plan), "P5")


def test_T_PLAN_14_invalid_status_fails():
    plan = good_plan()
    plan["steps"][0]["status"] = "done-ish"
    assert has(check_plan(plan), "P6")


def test_T_PLAN_15_done_step_with_unfinished_dependency_fails():
    plan = good_plan()
    plan["steps"][2]["status"] = "complete"     # s3 complete, but s2 is pending
    assert has(check_plan(plan), "P6")


def test_T_PLAN_16_done_steps_in_order_pass():
    plan = good_plan()
    plan["steps"][0]["status"] = "verified"
    plan["steps"][1]["status"] = "complete"
    assert check_plan(plan)["status"] == PASS


def test_T_PLAN_17_big_plan_does_not_crash():
    steps = [step("s0")] + [step(f"s{i}", [f"s{i-1}"]) for i in range(1, 3000)]
    assert check_plan({"plan_id": "BIG", "goal": "long chain", "steps": steps})["status"] == PASS


@st.composite
def random_dag(draw):
    """n steps; each step may depend on any EARLIER steps, so no cycle exists."""
    n = draw(st.integers(1, 15))
    deps = [draw(st.lists(st.integers(0, i - 1), unique=True, max_size=3)) if i else []
            for i in range(n)]
    return deps


def plan_from(deps):
    return {"plan_id": "SYN-PROP", "goal": "random plan",
            "steps": [step(f"s{i}", [f"s{j}" for j in d]) for i, d in enumerate(deps)]}


@given(random_dag())
def test_T_PLAN_PROP_01_a_plan_without_loops_always_passes(deps):
    assert check_plan(plan_from(deps))["status"] == PASS


@given(random_dag(), st.integers(2, 15))
def test_T_PLAN_PROP_02_adding_a_back_edge_is_always_caught(deps, n):
    # Make a guaranteed chain s(n-1) -> ... -> s0, then close the loop s0 -> s(n-1).
    chain = [[]] + [[i - 1] for i in range(1, n)]
    plan = plan_from(chain)
    plan["steps"][0]["dependencies"] = [f"s{n-1}"]
    assert has(check_plan(plan), "P4")
