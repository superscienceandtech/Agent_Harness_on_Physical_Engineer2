import pytest

from verifier import PASS, WARNING, verify


def result_with_source(source):
    return {
        "task_id": "SYN-BEAM-001",
        "inputs": {"w": {"value": 10, "unit": "kN/m"},
                   "L": {"value": 6, "unit": "m"}},
        "result": {"value": 45.0, "unit": "kN*m"},
        "sources": {"w": "synthetic spec, line 1", "L": source},
    }


@pytest.mark.parametrize("source", [None, "", "   ", 42, [], {}])
def test_invalid_source_is_reported(source):
    report = verify(result_with_source(source))
    assert report["status"] == WARNING
    assert any(f["check"] == "A4" and f["status"] == WARNING
               for f in report["findings"])


def test_missing_source_is_reported():
    result = result_with_source("synthetic spec, line 2")
    del result["sources"]["L"]
    assert verify(result)["status"] == WARNING


def test_valid_source_passes():
    assert verify(result_with_source("synthetic spec, line 2"))["status"] == PASS
