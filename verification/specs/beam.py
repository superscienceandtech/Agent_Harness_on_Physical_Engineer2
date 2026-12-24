"""Synthetic example 1: simply supported beam, uniform load.

Independent method: derive the maximum moment from equilibrium with SymPy,
so we never reuse the agent's formula.
"""
import sympy as sp

from checks.common import FAIL, finding
from checks.spec import Spec

# --- Independent method ----------------------------------------------------
_x, _w, _L = sp.symbols("x w L", positive=True)
_reaction = _w * _L / 2                          # support reaction
_moment = _reaction * _x - _w * _x**2 / 2        # bending moment at x
_x_peak = sp.solve(sp.diff(_moment, _x), _x)[0]  # where the moment peaks
_m_max = sp.lambdify((_w, _L), _moment.subs(_x, _x_peak))


def independent_max_moment(w, length):
    """Maximum bending moment (kN*m), computed without the agent's formula."""
    return float(_m_max(w, length))


def check_limits(w, length):
    """A6: values must make physical sense."""
    out = []
    if length <= 0:
        out.append(finding("A6", FAIL, "Medium", "Span L must be greater than 0"))
    if w < 0:
        out.append(finding("A6", FAIL, "Medium", "Load w must not be negative"))
    return out


BEAM = Spec(
    name="beam_max_moment",
    input_units={"w": "kN/m", "L": "m"},   # load and span
    result_unit="kN*m",                    # maximum bending moment
    independent_fn=lambda v: independent_max_moment(v["w"], v["L"]),
    limits_fn=lambda v: check_limits(v["w"], v["L"]),
)
