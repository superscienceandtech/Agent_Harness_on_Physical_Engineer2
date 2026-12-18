"""A Spec describes one kind of engineering result so the same checks can
verify any calculation (beam moment, cable voltage drop, ...)."""
from dataclasses import dataclass
from typing import Callable, Dict, Tuple


@dataclass(frozen=True)
class Spec:
    name: str                         # e.g. "beam_max_moment"
    input_units: Dict[str, str]       # expected unit for each input
    result_unit: str                  # expected unit of the result
    independent_fn: Callable          # values dict -> independent answer
    limits_fn: Callable               # values dict -> list of A6 findings
    required_fields: Tuple[str, ...] = ("task_id", "inputs", "result", "sources")
