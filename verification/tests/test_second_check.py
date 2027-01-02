"""The verifier must agree with a second method (exact fractions)."""
from qa.second_check import run


def test_T_SECOND_01_no_disagreement_with_fraction_arithmetic():
    assert run(count=400) == {"cases": 400, "false_positives": 0, "false_negatives": 0}
