"""D1 to D3: is the deliverable file there, readable and clear?

D1 missing or empty file | D2 malformed or contradictory content
D3 too large or could not be read, so the answer is UNKNOWN
"""
import json
from pathlib import Path

from .common import FAIL, UNKNOWN, finding, never_crash, summarise

MAX_BYTES = 5_000_000  # refuse to load huge files


class _Contradiction(ValueError):
    pass


def _no_repeated_keys(pairs):
    """Plain JSON silently keeps the last value of a repeated key. We refuse."""
    out = {}
    for key, value in pairs:
        if key in out:
            raise _Contradiction(f"key {key!r} appears twice")
        out[key] = value
    return out


def _no_constants(name):
    raise _Contradiction(f"{name} is not a valid number")


@never_crash
def check_deliverable(path):
    """Check one JSON deliverable. PASS only means: present and readable."""
    path = Path(path)
    if not path.is_file():
        return summarise([finding("D1", FAIL, "Critical", "Deliverable file is missing")])
    size = path.stat().st_size
    if size == 0:
        return summarise([finding("D1", FAIL, "Critical", "Deliverable file is empty")])
    if size > MAX_BYTES:
        return summarise([finding("D3", UNKNOWN, "Medium", "File is too large to check")])
    try:
        json.loads(path.read_text(encoding="utf-8"),
                   object_pairs_hook=_no_repeated_keys, parse_constant=_no_constants)
    except UnicodeDecodeError:
        return summarise([finding("D2", FAIL, "High", "File is not readable UTF-8 text")])
    except _Contradiction as error:
        return summarise([finding("D2", FAIL, "High", f"Contradictory content: {error}")])
    except json.JSONDecodeError as error:
        return summarise([finding("D2", FAIL, "High", f"Malformed JSON at line {error.lineno}")])
    except (RecursionError, ValueError, OSError) as error:
        return summarise([finding("D3", UNKNOWN, "High",
                                  f"Parser failed ({type(error).__name__}): needs review")])
    return summarise([])
