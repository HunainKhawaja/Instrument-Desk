"""Minimize a unimodal function on a finite interval."""
import math
from .common import result, interval, iteration_settings


def solve(f, a, b, tolerance=1e-6, max_iterations=100):
    interval(a, b)
    iteration_settings(tolerance, max_iterations)
    ratio = (math.sqrt(5) - 1) / 2
    c, d = b - ratio * (b - a), a + ratio * (b - a)
    fc, fd = f(c), f(d)
    rows = []
    for i in range(1, max_iterations + 1):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - ratio * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + ratio * (b - a)
            fd = f(d)
        x = (a + b) / 2
        rows.append({"Iteration": i, "a": a, "b": b, "x": x, "f(x)": f(x), "Interval width": b - a})
        if b - a <= tolerance:
            return result(x, rows, "The interval must contain a unimodal function for the usual guarantee.", metrics={"f(x)": f(x), "Interval width": b - a})
    return result(x, rows, "Iteration limit reached. Check unimodality and the initial interval.", False,
                  {"f(x)": f(x), "Interval width": b - a})
