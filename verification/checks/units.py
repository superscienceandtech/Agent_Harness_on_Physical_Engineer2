"""A2: unit check."""
from .common import FAIL, finding


def check_units(res, spec):
    """Every number must carry exactly the expected unit."""
    out = []
    inputs = res["inputs"] if isinstance(res["inputs"], dict) else {}
    for name, expected in spec.input_units.items():
        item = inputs.get(name)
        if not isinstance(item, dict) or item.get("value") is None:
            continue  # already reported as missing by check_inputs
        unit = item.get("unit")
        if unit != expected:
            out.append(finding("A2", FAIL, "High",
                               f"Input '{name}' has unit {unit!r}, expected {expected!r}"))
    result = res["result"] if isinstance(res["result"], dict) else {}
    if result.get("unit") != spec.result_unit:
        out.append(finding("A2", FAIL, "High",
                           f"Result has unit {result.get('unit')!r}, "
                           f"expected {spec.result_unit!r}"))
    return out
