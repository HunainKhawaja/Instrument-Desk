"""Construct divided differences, then evaluate the Newton polynomial."""
import numpy as np
from .common import result, points


def solve(x, y, target):
    x, y = points(x, y)
    if len(x) > 20:
        raise ValueError("Use at most 20 points for global polynomial interpolation.")
    n = len(x)
    table = np.zeros((n, n))
    table[:, 0] = y
    for j in range(1, n):
        for i in range(n - j):
            table[i, j] = (table[i + 1, j - 1] - table[i, j - 1]) / (x[i + j] - x[i])

    def polynomial(t):
        answer = table[0, n - 1]
        for j in range(n - 2, -1, -1):
            answer = answer * (t - x[j]) + table[0, j]
        return float(answer)

    rows = []
    for i in range(n):
        row = {"x": x[i]}
        for j in range(n):
            row[f"Order {j}"] = table[i, j] if i + j < n else None
        rows.append(row)
    grid = np.linspace(min(x[0], target), max(x[-1], target), 250)
    return result(polynomial(target), rows, "The first row contains the Newton coefficients. Outside the data interval the result is extrapolation.",
                  plot_x=grid, plot_y=[polynomial(t) for t in grid], data_x=x, data_y=y)
