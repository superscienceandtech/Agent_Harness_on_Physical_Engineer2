"""
Independent verifier (beam example). Entry point kept from the 18 Dec version.

The real work now lives in two places:
  checks/  reusable checks: A1 arithmetic | A2 units | A3 inputs
           A4 sources | A5 schema | A6 limits (inside each spec)
  specs/   one file per synthetic example (beam now, more later)

New on 22 Dec: verify_cable, check_plan, check_solution.
Everything below keeps the OLD names and signatures, so the existing
tests keep working unchanged.
"""
from checks import engine
from checks.arithmetic import check_arithmetic as _check_arithmetic
from checks.common import (ABS_TOL, FAIL, PASS, REL_TOL, UNKNOWN,  # noqa: F401
                           WARNING, finding, is_number, summarise)
from checks.files import check_deliverable  # noqa: F401
from checks.inputs import check_inputs as _check_inputs
from checks.schema import check_schema as _check_schema
from checks.sources import check_sources as _check_sources
from checks.units import check_units as _check_units
from checks.plan import check_plan  # noqa: F401
from checks.solution import check_solution  # noqa: F401
from specs.beam import BEAM, check_limits, independent_max_moment  # noqa: F401
from specs.cable import CABLE

_is_number = is_number
REQUIRED_FIELDS = list(BEAM.required_fields)
EXPECTED_INPUT_UNITS = BEAM.input_units
EXPECTED_RESULT_UNIT = BEAM.result_unit


def check_schema(res):
    return _check_schema(res, BEAM.required_fields)


def check_inputs(inputs):
    return _check_inputs(inputs, BEAM)


def check_units(res):
    return _check_units(res, BEAM)


def check_sources(res):
    return _check_sources(res, BEAM)


def check_arithmetic(w, length, claimed):
    return _check_arithmetic({"w": w, "L": length}, claimed, BEAM)


def verify(res):
    """Run all checks on one beam result and return a report."""
    return engine.verify(res, BEAM)


def verify_cable(res):
    """Run all checks on one cable voltage-drop result and return a report."""
    return engine.verify(res, CABLE)
