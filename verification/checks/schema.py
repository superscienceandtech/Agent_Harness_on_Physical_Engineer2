"""A5: output format check."""
from .common import FAIL, finding


def check_schema(res, required_fields):
    """The result must be a dict with all required fields."""
    if not isinstance(res, dict):
        return [finding("A5", FAIL, "Medium", "Result must be a dictionary")]
    return [finding("A5", FAIL, "Medium", f"Missing required field: {name}")
            for name in required_fields if name not in res]
