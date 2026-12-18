"""A4: traceability check."""
from .common import WARNING, finding


def check_sources(res, spec):
    """Every input must point to a source."""
    sources = res["sources"] if isinstance(res["sources"], dict) else {}
    return [finding("A4", WARNING, "Medium", f"Input '{name}' has no source")
            for name in spec.input_units
            if not str(sources.get(name, "")).strip()]
