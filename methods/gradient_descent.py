"""One-dimensional gradient descent with a fixed learning rate."""
import math
from .common import result, iteration_settings, finite_iterate


def solve(f, derivative, x0, learning_rate=0.1, tolerance=1e-6, max_iterations=100):
    iteration_settings(tolerance, max_iterations)
    if not math.isfinite(learning_rate) or learning_rate <= 0:
        raise ValueError("The learning rate must be positive and finite.")
    x, rows = x0, []
    for i in range(1, max_iterations + 1):
        gradient = derivative(x)
        if abs(gradient) <= tolerance:
            return result(x, rows, "A small gradient indicates a stationary point. It does not prove a global minimum.",
                          metrics={"f(x)": f(x), "Gradient magnitude": abs(gradient)})
        new_x = x - learning_rate * gradient
        finite_iterate(new_x)
        rows.append({"Iteration": i, "x": new_x, "f(x)": f(new_x),
                     "Gradient magnitude": abs(derivative(new_x)), "Step change": abs(new_x - x)})
        x = new_x
    gradient = abs(derivative(x))
    return result(x, rows, "A small gradient indicates a stationary point, not necessarily a global minimum." if gradient <= tolerance else "Iteration limit reached. Try a smaller learning rate or more iterations.",
                  gradient <= tolerance, {"f(x)": f(x), "Gradient magnitude": gradient})
