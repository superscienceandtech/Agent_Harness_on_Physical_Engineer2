"""Tests for the second synthetic example: cable voltage drop.

Worked by hand: I = 20 A, L = 50 m, A = 6 mm^2, rho = 0.0172 ohm*mm^2/m
  loop resistance = 2 * 0.0172 * 50 / 6 = 0.28667 ohm
  voltage drop    = 20 * 0.28667        = 5.7333 V
"""
from hypothesis import given, strategies as st

from verifier import FAIL, PASS, UNKNOWN, WARNING, verify, verify_cable


def good_cable():
    """A correct agent result. Tests copy it and then break one thing."""
    return {
        "task_id": "SYN-CABLE-001",
        "inputs": {"I": {"value": 20, "unit": "A"},
                   "L": {"value": 50, "unit": "m"},
                   "A": {"value": 6, "unit": "mm^2"},
                   "rho": {"value": 0.0172, "unit": "ohm*mm^2/m"}},
        "result": {"value": 5.7333, "unit": "V"},
        "sources": {"I": "synthetic spec, line 1", "L": "synthetic spec, line 2",
                    "A": "synthetic spec, line 3", "rho": "synthetic spec, line 4"},
    }


def has(report, check, status):
    """True if the report contains a finding with this check ID and status."""
    return any(f["check"] == check and f["status"] == status
               for f in report["findings"])


def test_T_CABLE_01_correct_result_passes():
    report = verify_cable(good_cable())
    assert report["status"] == PASS
    assert report["findings"] == []


def test_T_CABLE_02_forgetting_the_return_wire_is_caught():
    res = good_cable()
    res["result"]["value"] = 2.8667   # half the true value: one-way only
    report = verify_cable(res)
    assert report["status"] == FAIL
    assert has(report, "A1", FAIL)
    assert report["findings"][0]["severity"] == "Critical"


def test_T_CABLE_03_area_in_wrong_unit_is_caught():
    res = good_cable()
    res["inputs"]["A"] = {"value": 0.000006, "unit": "m^2"}  # seeded unit error
    report = verify_cable(res)
    assert report["status"] == FAIL
    assert has(report, "A2", FAIL)


def test_T_CABLE_04_missing_resistivity_is_flagged_not_guessed():
    res = good_cable()
    del res["inputs"]["rho"]
    report = verify_cable(res)
    assert has(report, "A3", FAIL)
    assert not has(report, "A1", FAIL)  # arithmetic was not "checked"


def test_T_CABLE_05_zero_cross_section_fails():
    res = good_cable()
    res["inputs"]["A"]["value"] = 0
    assert has(verify_cable(res), "A6", FAIL)


def test_T_CABLE_06_negative_current_fails():
    res = good_cable()
    res["inputs"]["I"]["value"] = -20
    assert has(verify_cable(res), "A6", FAIL)


def test_T_CABLE_07_conflicting_lengths_need_review():
    res = good_cable()
    res["inputs"]["L"]["value"] = [50, 55]
    report = verify_cable(res)
    assert report["status"] == UNKNOWN  # never PASS
    assert has(report, "A3", WARNING)


def test_T_CABLE_08_input_without_source_is_reported():
    res = good_cable()
    del res["sources"]["rho"]
    report = verify_cable(res)
    assert report["status"] == WARNING
    assert has(report, "A4", WARNING)


def test_T_CABLE_09_zero_current_gives_zero_drop():
    res = good_cable()
    res["inputs"]["I"]["value"] = 0
    res["result"]["value"] = 0.0
    assert verify_cable(res)["status"] == PASS


def test_T_CABLE_10_beam_result_is_never_accepted_as_a_cable():
    beam = {"task_id": "SYN-BEAM-001",
            "inputs": {"w": {"value": 10, "unit": "kN/m"},
                       "L": {"value": 6, "unit": "m"}},
            "result": {"value": 45.0, "unit": "kN*m"},
            "sources": {"w": "s", "L": "s"}}
    assert verify_cable(beam)["status"] == FAIL   # wrong checker for this task
    assert verify(beam)["status"] == PASS         # right checker still passes


@given(current=st.floats(0.1, 500), length=st.floats(1, 1000),
       area=st.floats(1, 300), rho=st.floats(0.01, 0.03))
def test_T_CABLE_PROP_01_correct_result_always_passes(current, length, area, rho):
    res = good_cable()
    res["inputs"]["I"]["value"] = current
    res["inputs"]["L"]["value"] = length
    res["inputs"]["A"]["value"] = area
    res["inputs"]["rho"]["value"] = rho
    res["result"]["value"] = current * 2 * rho * length / area
    assert verify_cable(res)["status"] == PASS


@given(current=st.floats(0.1, 500), length=st.floats(1, 1000),
       area=st.floats(1, 300), rho=st.floats(0.01, 0.03))
def test_T_CABLE_PROP_02_two_percent_error_is_always_caught(current, length, area, rho):
    res = good_cable()
    res["inputs"]["I"]["value"] = current
    res["inputs"]["L"]["value"] = length
    res["inputs"]["A"]["value"] = area
    res["inputs"]["rho"]["value"] = rho
    res["result"]["value"] = current * 2 * rho * length / area * 1.02
    assert has(verify_cable(res), "A1", FAIL)
