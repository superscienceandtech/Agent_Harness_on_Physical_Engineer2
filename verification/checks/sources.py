"""A4: traceability check."""
from .common import WARNING, finding


def check_sources(res, spec):
    """Every input must point to a source.

    A source must be real, non-empty text. None, numbers, lists and blank
    text do not count (fix from Rini, PR #16, kept in the split version).
    """
    sources = res["sources"] if isinstance(res["sources"], dict) else {}
    return [finding("A4", WARNING, "Medium", f"Input '{name}' has no source")
            for name in spec.input_units
            if not isinstance(sources.get(name), str) or not sources[name].strip()]
