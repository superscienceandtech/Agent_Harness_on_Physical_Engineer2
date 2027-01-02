"""Initial test catalogue for the verifier (synthetic beam example).

Test IDs match docs/verification_strategy.md section 5.
Worked by hand: w = 10 kN/m, L = 6 m  ->  M = 10 * 6^2 / 8 = 45 kN*m
"""
import copy

import pytest
from hypothesis import given, strategies as st

from verifier import FAIL, PASS, UNKNOWN, WARNING, verify


def good_result():
    """A correct agent result. Tests copy it and then break one thing."""
    return {
        "task_id": "SYN-BEAM-001",
        "inputs": {"w": {"value": 10, "unit": "kN/m"},
                   "L": {"value": 6, "unit": "m"}},
        "result": {"value": 45.0, "unit": "kN*m"},
        "sources": {"w": "synthetic spec, line 1", "L": "synthetic spec, line 2"},
    }


def has(report, check, status):
    """True if the report contains a finding with this check ID and status."""
    return any(f["check"] == check and f["status"] == status
               for f in report["findings"])


# ---- Positive ------------------------------------------------------------
def test_T_PASS_01_correct_result_passes():
    report = verify(good_result())
    assert report["status"] == PASS
    assert report["findings"] == []


# ---- VR-01 arithmetic (T-ARITH) -----------------------------------------
def test_T_ARITH_01_wrong_value_fails_as_critical():
    res = good_result()
    res["result"]["value"] = 54.0
    report = verify(res)
    assert report["status"] == FAIL
    assert has(report, "A1", FAIL)
    assert report["findings"][0]["severity"] == "Critical"


def test_T_ARITH_02_inside_tolerance_passes():
    res = good_result()
    res["result"]["value"] = 45.04   # 0.089 percent off
    assert verify(res)["status"] == PASS


def test_T_ARITH_03_just_outside_tolerance_fails():
    res = good_result()
    res["result"]["value"] = 45.05   # 0.111 percent off
    assert has(verify(res), "A1", FAIL)


def test_T_ARITH_04_result_not_a_number_fails():
    res = good_result()
    res["result"]["value"] = "forty-five"
    assert has(verify(res), "A1", FAIL)


# ---- VR-02 units (T-UNIT) -----------------------------------------------
def test_T_UNIT_01_span_in_mm_is_caught():
    res = good_result()
    res["inputs"]["L"] = {"value": 6000, "unit": "mm"}  # seeded unit error
    report = verify(res)
    assert report["status"] == FAIL
    assert has(report, "A2", FAIL)


def test_T_UNIT_02_wrong_result_unit_is_caught():
    res = good_result()
    res["result"]["unit"] = "N*m"
    assert has(verify(res), "A2", FAIL)


def test_T_UNIT_03_missing_unit_is_caught():
    res = good_result()
    del res["inputs"]["w"]["unit"]
    assert has(verify(res), "A2", FAIL)


# ---- VR-03 / VR-04 missing and conflicting inputs (T-MISS, T-CONF) ------
def test_T_MISS_01_missing_input_is_flagged_not_guessed():
    res = good_result()
    del res["inputs"]["w"]
    report = verify(res)
    assert report["status"] == FAIL
    assert has(report, "A3", FAIL)
    assert not has(report, "A1", FAIL)  # arithmetic was not "checked"
    assert any("not checked" in f["message"] for f in report["findings"])


def test_T_MISS_02_none_value_is_flagged():
    res = good_result()
    res["inputs"]["L"]["value"] = None
    assert has(verify(res), "A3", FAIL)


def test_T_CONF_01_conflicting_values_need_review():
    res = good_result()
    res["inputs"]["L"]["value"] = [6, 6.5]
    report = verify(res)
    assert report["status"] == UNKNOWN  # never PASS
    assert has(report, "A3", WARNING)
    assert "6.5" in str(report["findings"])  # both values are shown


# ---- VR-05 traceability (T-TRACE) ----------------------------------------
def test_T_TRACE_01_input_without_source_is_reported():
    res = good_result()
    del res["sources"]["L"]
    report = verify(res)
    assert report["status"] == WARNING
    assert has(report, "A4", WARNING)


# ---- VR-06 output format (T-SCHEMA) -------------------------------------
def test_T_SCHEMA_01_missing_field_is_reported():
    res = good_result()
    del res["result"]
    report = verify(res)
    assert report["status"] == FAIL
    assert has(report, "A5", FAIL)


@pytest.mark.parametrize("bad", [None, "45 kN*m", [45.0], 45.0])
def test_T_SCHEMA_02_result_must_be_a_dict(bad):
    assert has(verify(bad), "A5", FAIL)


# ---- VR-07 boundary values (T-BOUND) ------------------------------------
@pytest.mark.parametrize("length", [0, -6])
def test_T_BOUND_01_zero_or_negative_span_fails(length):
    res = good_result()
    res["inputs"]["L"]["value"] = length
    assert has(verify(res), "A6", FAIL)


def test_T_BOUND_02_negative_load_fails():
    res = good_result()
    res["inputs"]["w"]["value"] = -10
    assert has(verify(res), "A6", FAIL)


def test_T_BOUND_03_zero_load_gives_zero_moment():
    res = good_result()
    res["inputs"]["w"]["value"] = 0
    res["result"]["value"] = 0.0
    assert verify(res)["status"] == PASS


def test_T_BOUND_04_very_large_values_pass():
    res = good_result()
    res["inputs"]["w"]["value"] = 1e6
    res["inputs"]["L"]["value"] = 1e3
    res["result"]["value"] = 1e6 * 1e3**2 / 8
    assert verify(res)["status"] == PASS


# ---- Property tests (Hypothesis) ----------------------------------------
@given(w=st.floats(0.1, 1000), length=st.floats(0.1, 100))
def test_T_PROP_01_correct_result_always_passes(w, length):
    res = good_result()
    res["inputs"]["w"]["value"] = w
    res["inputs"]["L"]["value"] = length
    res["result"]["value"] = w * length**2 / 8
    assert verify(res)["status"] == PASS


@given(w=st.floats(0.1, 1000), length=st.floats(0.1, 100))
def test_T_PROP_02_one_percent_error_is_always_caught(w, length):
    res = good_result()
    res["inputs"]["w"]["value"] = w
    res["inputs"]["L"]["value"] = length
    res["result"]["value"] = w * length**2 / 8 * 1.01
    assert has(verify(res), "A1", FAIL)
    