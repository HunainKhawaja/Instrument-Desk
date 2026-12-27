"""Find a fixed point of x = g(x)."""
from .common import result, iteration_settings, finite_iterate


def solve(g, x0, tolerance=1e-6, max_iterations=100):
    iteration_settings(tolerance, max_iterations)
    rows = []
    x = x0
    for i in range(1, max_iterations + 1):
        new_x = g(x)
        finite_iterate(new_x)
        step = abs(new_x - x)
        residual = abs(g(new_x) - new_x)
        rows.append({"Iteration": i, "x": new_x, "Step change": step, "Fixed-point residual": residual})
        x = new_x
        if residual <= tolerance:
            return result(x, rows, metrics={"Residual |g(x)-x|": residual})
    return result(x, rows, "Iteration limit reached. This rearrangement may not converge.", False,
                  {"Residual |g(x)-x|": residual})
