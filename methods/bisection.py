"""Repeatedly halve an interval that brackets a root."""
from .common import result, interval, iteration_settings


def solve(f, a, b, tolerance=1e-6, max_iterations=100):
    interval(a, b)
    iteration_settings(tolerance, max_iterations)
    fa, fb = f(a), f(b)
    if fa == 0 or fb == 0:
        return result(a if fa == 0 else b, metrics={"Residual |f(x)|": 0.0})
    if (fa > 0) == (fb > 0):
        raise ValueError("Bisection needs opposite signs at the two endpoints.")
    rows = []
    for i in range(1, max_iterations + 1):
        midpoint = a + (b - a) / 2
        fm = f(midpoint)
        bound = (b - a) / 2
        rows.append({"Iteration": i, "a": a, "b": b, "x": midpoint,
                     "f(x)": fm, "Error bound": bound})
        if abs(fm) <= tolerance or bound <= tolerance:
            return result(midpoint, rows, metrics={"Residual |f(x)|": abs(fm), "Interval bound": bound})
        if (fa > 0) != (fm > 0):
            b = midpoint
        else:
            a, fa = midpoint, fm
    return result(midpoint, rows, "Iteration limit reached; try a larger limit.", False,
                  {"Residual |f(x)|": abs(fm), "Interval bound": bound})
