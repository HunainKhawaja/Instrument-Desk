"""Composite midpoint integration."""
from .common import result, interval, subdivisions


def solve(f, a, b, n=12):
    interval(a, b)
    subdivisions(n)
    h = (b - a) / n
    total, rows = 0.0, []
    for i in range(n):
        x = a + (i + 0.5) * h
        value = f(x)
        total += h * value
        rows.append({"Panel": i + 1, "Midpoint": x, "f(x)": value, "Contribution": h * value})
    return result(total, rows, "Composite midpoint rule; each subinterval contributes h * f(midpoint).", metrics={"Step h": h})
