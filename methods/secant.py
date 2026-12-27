"""Approximate the tangent slope using two previous points."""
from .common import result, iteration_settings, finite_iterate


def solve(f, x0, x1, tolerance=1e-6, max_iterations=100):
    iteration_settings(tolerance, max_iterations)
    if x0 == x1:
        raise ValueError("Secant needs two different starting values.")
    rows = []
    for i in range(1, max_iterations + 1):
        f0, f1 = f(x0), f(x1)
        if abs(f1) <= tolerance:
            return result(x1, rows, metrics={"Residual |f(x)|": abs(f1)})
        if abs(f0) <= tolerance:
            return result(x0, rows, metrics={"Residual |f(x)|": abs(f0)})
        if f1 == f0:
            raise ValueError("The secant slope is zero. Choose different starting values.")
        new_x = x1 - f1 * (x1 - x0) / (f1 - f0)
        finite_iterate(new_x)
        residual = abs(f(new_x))
        rows.append({"Iteration": i, "x": new_x, "f(x)": f(new_x), "Step change": abs(new_x - x1)})
        if residual <= tolerance:
            return result(new_x, rows, metrics={"Residual |f(x)|": residual})
        x0, x1 = x1, new_x
    return result(x1, rows, "Iteration limit reached; try different starting values.", False,
                  {"Residual |f(x)|": residual})
