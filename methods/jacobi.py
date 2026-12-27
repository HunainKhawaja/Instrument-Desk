"""Compute all new entries using only the previous iterate."""
import numpy as np
from .common import result, system, iteration_settings, finite_iterate


def solve(A, b, tolerance=1e-6, max_iterations=100):
    A, b = system(A, b)
    iteration_settings(tolerance, max_iterations)
    if np.any(np.diag(A) == 0):
        raise ValueError("Jacobi requires nonzero diagonal entries. Reorder the equations.")
    x, rows = np.zeros(len(b)), []
    for k in range(1, max_iterations + 1):
        new_x = np.zeros(len(b))
        for i in range(len(b)):
            subtotal = np.dot(A[i], x) - A[i, i] * x[i]
            new_x[i] = (b[i] - subtotal) / A[i, i]
        finite_iterate(new_x)
        residual = float(np.linalg.norm(A @ new_x - b, np.inf))
        rows.append({"Iteration": k, **{f"x{i + 1}": v for i, v in enumerate(new_x)},
                     "Residual": residual, "Step change": float(np.linalg.norm(new_x - x, np.inf))})
        x = new_x
        if residual <= tolerance:
            return result(x, rows, "Started from the zero vector. Stopped on the infinity norm of Ax-b.", metrics={"Residual ||Ax-b||∞": residual})
    return result(x, rows, "Iteration limit reached. Diagonal dominance is a useful sufficient condition for convergence.", False,
                  {"Residual ||Ax-b||∞": residual})
