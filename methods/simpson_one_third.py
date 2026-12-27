"""Composite Simpson's 1/3 rule with an even number of subintervals."""
from .common import result, interval, subdivisions


def solve(f, a, b, n=12):
    interval(a, b)
    subdivisions(n)
    if n % 2 != 0:
        raise ValueError("Simpson's 1/3 rule needs an even number of subintervals.")
    h = (b - a) / n
    total, rows = 0.0, []
    for i in range(n + 1):
        x = a + i * h
        weight = 1 if i in (0, n) else 4 if i % 2 else 2
        value = f(x)
        total += weight * value
        rows.append({"Node": i, "x": x, "f(x)": value, "Weight": weight})
    return result(h * total / 3, rows, "Weights follow 1, 4, 2, 4, ..., 1. Multiply the sum by h/3.", metrics={"Step h": h})
