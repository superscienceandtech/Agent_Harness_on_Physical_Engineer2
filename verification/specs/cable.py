"""Synthetic example 2: voltage drop in a single-phase two-wire cable.

Independent method: build the loop resistance from the material's
resistivity (out and back), then apply Ohm's law with SymPy.
Hand check: I = 20 A, L = 50 m, A = 6 mm^2, rho = 0.0172 ohm*mm^2/m
  loop resistance = 2 * 0.0172 * 50 / 6 = 0.28667 ohm
  voltage drop    = 20 * 0.28667       = 5.7333 V
"""
import sympy as sp

from checks.common import FAIL, finding
from checks.spec import Spec

# --- Independent method ----------------------------------------------------
_I, _rho, _L, _A = sp.symbols("I rho L A", positive=True)
_loop_resistance = _rho * (2 * _L) / _A     # current goes out and comes back
_drop = _I * _loop_resistance               # Ohm's law: V = I * R
_vd = sp.lambdify((_I, _rho, _L, _A), _drop)


def independent_voltage_drop(current, rho, length, area):
    """Voltage drop (V), computed without the agent's formula."""
    return float(_vd(current, rho, length, area))


def check_limits(current, rho, length, area):
    """A6: values must make physical sense."""
    out = []
    if current < 0:
        out.append(finding("A6", FAIL, "Medium", "Current I must not be negative"))
    if length <= 0:
        out.append(finding("A6", FAIL, "Medium", "Cable length L must be greater than 0"))
    if area <= 0:
        out.append(finding("A6", FAIL, "Medium", "Cross-section A must be greater than 0"))
    if rho <= 0:
        out.append(finding("A6", FAIL, "Medium", "Resistivity rho must be greater than 0"))
    return out


CABLE = Spec(
    name="cable_voltage_drop",
    input_units={"I": "A", "L": "m", "A": "mm^2", "rho": "ohm*mm^2/m"},
    result_unit="V",
    independent_fn=lambda v: independent_voltage_drop(v["I"], v["rho"], v["L"], v["A"]),
    limits_fn=lambda v: check_limits(v["I"], v["rho"], v["L"], v["A"]),
)
