"""Reuse newly updated entries immediately within each iteration."""
import numpy as np
from .common import result, system, iteration_settings, finite_iterate


def solve(A, b, tolerance=1e-6, max_iterations=100):
    A, b = system(A, b)
    iteration_settings(tolerance, max_iterations)
    if np.any(np.diag(A) == 0):
        raise ValueError("Gauss-Seidel requires nonzero diagonal entries. Reorder the equations.")
    x, rows = np.zeros(len(b)), []
    for k in range(1, max_iterations + 1):
        previous = x.copy()
        for i in range(len(b)):
            subtotal = np.dot(A[i, :i], x[:i]) + np.dot(A[i, i + 1:], previous[i + 1:])
            x[i] = (b[i] - subtotal) / A[i, i]
        finite_iterate(x)
        residual = float(np.linalg.norm(A @ x - b, np.inf))
        rows.append({"Iteration": k, **{f"x{i + 1}": v for i, v in enumerate(x)},
                     "Residual": residual, "Step change": float(np.linalg.norm(x - previous, np.inf))})
        if residual <= tolerance:
            return result(x, rows, "Started from the zero vector. Updated entries are reused immediately.", metrics={"Residual ||Ax-b||∞": residual})
    return result(x, rows, "Iteration limit reached. This system may not converge with Gauss-Seidel.", False,
                  {"Residual ||Ax-b||∞": residual})
