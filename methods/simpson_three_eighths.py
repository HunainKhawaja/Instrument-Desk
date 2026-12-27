"""Composite Simpson's 3/8 rule."""
from .common import result, interval, subdivisions


def solve(f, a, b, n=12):
    interval(a, b)
    subdivisions(n)
    if n % 3 != 0:
        raise ValueError("Simpson's 3/8 rule needs a multiple of 3 subintervals.")
    h = (b - a) / n
    total, rows = 0.0, []
    for i in range(n + 1):
        x = a + i * h
        weight = 1 if i in (0, n) else 2 if i % 3 == 0 else 3
        value = f(x)
        total += weight * value
        rows.append({"Node": i, "x": x, "f(x)": value, "Weight": weight})
    return result(3 * h * total / 8, rows, "Interior weights are 2 at multiples of 3 and 3 elsewhere. Scale the sum by 3h/8.", metrics={"Step h": h})
