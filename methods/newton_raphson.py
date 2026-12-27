"""Use the tangent line: x_new = x - f(x) / f'(x)."""
from .common import result, iteration_settings, finite_iterate


def solve(f, derivative, x0, tolerance=1e-6, max_iterations=100):
    iteration_settings(tolerance, max_iterations)
    x, rows = x0, []
    if abs(f(x)) <= tolerance:
        return result(x, metrics={"Residual |f(x)|": abs(f(x))})
    for i in range(1, max_iterations + 1):
        slope = derivative(x)
        if slope == 0:
            raise ValueError("The derivative is zero. Choose a different starting value.")
        new_x = x - f(x) / slope
        finite_iterate(new_x)
        residual = abs(f(new_x))
        rows.append({"Iteration": i, "x": new_x, "f(x)": f(new_x), "Step change": abs(new_x - x)})
        if residual <= tolerance:
            return result(new_x, rows, metrics={"Residual |f(x)|": residual})
        if new_x == x:
            return result(x, rows, "Precision limit reached before the residual met tolerance.", False,
                          {"Residual |f(x)|": residual})
        x = new_x
    return result(x, rows, "Iteration limit reached; convergence is not guaranteed.", False,
                  {"Residual |f(x)|": residual})
