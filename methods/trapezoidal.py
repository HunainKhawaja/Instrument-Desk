"""Composite trapezoidal integration."""
from .common import result, interval, subdivisions


def solve(f, a, b, n=12):
    interval(a, b)
    subdivisions(n)
    h = (b - a) / n
    total, rows = 0.0, []
    for i in range(n + 1):
        x = a + i * h
        weight = 0.5 if i in (0, n) else 1.0
        value = f(x)
        total += h * weight * value
        rows.append({"Node": i, "x": x, "f(x)": value, "Weight": weight})
    return result(total, rows, "Endpoint weights are 1/2. Interior weights are 1. Multiply the weighted sum by h.", metrics={"Step h": h})
