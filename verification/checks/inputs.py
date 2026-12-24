"""A3: missing and conflicting inputs."""
from .common import FAIL, WARNING, finding, is_number


def check_inputs(inputs, spec):
    """Inputs must exist, be numeric and not conflict with each other."""
    out = []
    for name in spec.input_units:
        item = inputs.get(name) if isinstance(inputs, dict) else None
        value = item.get("value") if isinstance(item, dict) else None
        if value is None:
            out.append(finding("A3", FAIL, "High",
                               f"Input '{name}' is missing (not guessed)"))
        elif isinstance(value, list):
            out.append(finding("A3", WARNING, "High",
                               f"Input '{name}' has conflicting values {value}"))
        elif not is_number(value):
            out.append(finding("A3", FAIL, "High",
                               f"Input '{name}' is not a valid number: {value!r}"))
    return out
