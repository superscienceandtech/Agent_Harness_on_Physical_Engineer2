"""Second method: compare verifier decisions with exact fraction arithmetic.

Run from verification/:  python3 -m qa.second_check
Synthetic random cases with a fixed seed, so every run gives the same numbers.
"""
import json
import random
from fractions import Fraction

from verifier import PASS, verify, verify_cable

# Claimed answer = true answer times this factor. None of them sit on the edge.
FACTORS = ["1", "1.0005", "0.9995", "1.002", "0.998", "1.01", "0.5", "2"]
TOLERANCE = Fraction(1, 1000)


def _result(task_id, inputs, value, unit):
    return {"task_id": task_id,
            "inputs": {k: {"value": v, "unit": u} for k, (v, u) in inputs.items()},
            "result": {"value": value, "unit": unit},
            "sources": {k: "synthetic" for k in inputs}}


def _case(rng, number):
    """Return (checker, data, should_pass) worked out with fractions only."""
    factor = Fraction(rng.choice(FACTORS))
    tenths = lambda: rng.randint(1, 1000) / 10
    if number % 2:
        w, length = tenths(), tenths()
        true = Fraction(str(w)) * Fraction(str(length)) ** 2 / 8
        inputs = {"w": (w, "kN/m"), "L": (length, "m")}
        checker, unit = verify, "kN*m"
    else:
        current, length, area = tenths(), tenths(), tenths()
        true = (2 * Fraction("0.0172") * Fraction(str(length)) * Fraction(str(current))
                / Fraction(str(area)))
        inputs = {"I": (current, "A"), "L": (length, "m"), "A": (area, "mm^2"),
                  "rho": (0.0172, "ohm*mm^2/m")}
        checker, unit = verify_cable, "V"
    claimed = float(true * factor)
    should_pass = abs(factor - 1) <= TOLERANCE
    return checker, _result(f"SYN-{number}", inputs, claimed, unit), should_pass


def run(count=2000, seed=26):
    rng = random.Random(seed)
    totals = {"cases": count, "false_positives": 0, "false_negatives": 0}
    for number in range(count):
        checker, data, should_pass = _case(rng, number)
        passed = checker(data)["status"] == PASS
        if passed and not should_pass:
            totals["false_positives"] += 1  # a wrong answer was accepted
        if should_pass and not passed:
            totals["false_negatives"] += 1  # a right answer was rejected
    return totals


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
