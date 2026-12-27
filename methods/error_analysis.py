"""Absolute and relative error against a supplied reference value."""
import math
from .common import result


def solve(reference, approximate):
    if not math.isfinite(reference) or not math.isfinite(approximate):
        raise ValueError("Both values must be finite.")
    absolute = abs(reference - approximate)
    relative = absolute / abs(reference) if reference != 0 else None
    rows = [{"Measure": "Reference", "Value": reference},
            {"Measure": "Approximation", "Value": approximate},
            {"Measure": "Absolute error", "Value": absolute},
            {"Measure": "Relative error", "Value": relative},
            {"Measure": "Relative error (%)", "Value": 100 * relative if relative is not None else None}]
    note = "Relative error is undefined for a zero reference." if relative is None else "The reference is supplied by you; it is not assumed to be an exact value."
    return result(absolute, rows, note, metrics={"Relative error": relative})
