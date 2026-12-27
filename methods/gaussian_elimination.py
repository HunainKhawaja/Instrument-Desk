"""Forward elimination followed by back substitution."""
import numpy as np
from .common import result, system, tiny_pivot


def solve(A, b, pivoting=True):
    A, b = system(A, b)
    original_A, original_b = A.copy(), b.copy()
    n, rows = len(b), []
    for k in range(n):
        if pivoting:
            pivot = k + int(np.argmax(np.abs(A[k:, k])))
            if pivot != k:
                A[[k, pivot]] = A[[pivot, k]]
                b[[k, pivot]] = b[[pivot, k]]
                rows.append({"Operation": f"Swap row {k + 1} with row {pivot + 1}", "Multiplier": None})
        if tiny_pivot(A[k, k], original_A):
            raise ValueError("Zero or numerically tiny pivot. Enable pivoting, or check for a singular matrix.")
        for i in range(k + 1, n):
            multiplier = A[i, k] / A[k, k]
            A[i, k:] -= multiplier * A[k, k:]
            b[i] -= multiplier * b[k]
            rows.append({"Operation": f"R{i + 1} = R{i + 1} - m * R{k + 1}", "Multiplier": multiplier})
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (b[i] - np.dot(A[i, i + 1:], x[i + 1:])) / A[i, i]
    return result(x, rows, "Partial pivoting selects the largest absolute entry in the current column." if pivoting else "Pivoting is disabled; this can fail even for an invertible matrix.",
                  metrics={"Residual ||Ax-b||∞": float(np.linalg.norm(original_A @ x - original_b, np.inf))},
                  matrices={"Upper triangular U": A, "Transformed b": b.reshape(-1, 1)})
