"""Build each Lagrange basis polynomial using ordinary loops."""
import numpy as np
from .common import result, points


def evaluate(x, y, target):
    answer = 0.0
    for i in range(len(x)):
        basis = 1.0
        for j in range(len(x)):
            if i != j:
                basis *= (target - x[j]) / (x[i] - x[j])
        answer += y[i] * basis
    return float(answer)


def solve(x, y, target):
    x, y = points(x, y)
    if len(x) > 20:
        raise ValueError("Use at most 20 points for global polynomial interpolation.")
    grid = np.linspace(min(x[0], target), max(x[-1], target), 250)
    values = [evaluate(x, y, t) for t in grid]
    return result(evaluate(x, y, target), [{"x": a, "y": b} for a, b in zip(x, y)],
                  "Outside the data interval this is extrapolation; high-degree polynomials can oscillate.",
                  plot_x=grid, plot_y=values, data_x=x, data_y=y)
