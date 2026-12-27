"""Second-order explicit midpoint Runge-Kutta for y' = f(x,y)."""
import math
from .common import result, ode_inputs, finite_iterate


def solve(f, x0, y0, end, h=0.1):
    ode_inputs(x0, y0, end, h)
    x, y = x0, y0
    rows = [{"Step": 0, "x": x, "y": y, "h": 0.0, "k1": None, "k2": None}]
    for i in range(1, math.ceil((end - x0) / h) + 1):
        next_x = min(x0 + i * h, end)
        step = next_x - x
        k1 = f(x, y)
        k2 = f(x + step / 2, y + step * k1 / 2)
        y = y + step * k2
        finite_iterate(y)
        x = next_x
        rows.append({"Step": i, "x": x, "y": y, "h": step, "k1": k1, "k2": k2})
    return result(y, rows, "k values are slopes, not h-scaled increments. The final step is shortened to reach the requested endpoint.",
                  plot_x=[row["x"] for row in rows], plot_y=[row["y"] for row in rows])
