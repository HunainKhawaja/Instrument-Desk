"""Construct L column by column so A = L L^T, then solve Ax=b."""
import numpy as np
from .common import result, system


def solve(A, b):
    A, b = system(A, b)
    if np.linalg.norm(A - A.T) > 1e-12 * np.linalg.norm(A):
        raise ValueError("Cholesky needs a symmetric positive definite matrix.")
    n = len(b)
    L = np.zeros_like(A)
    for i in range(n):
        for j in range(i + 1):
            subtotal = np.dot(L[i, :j], L[j, :j])
            if i == j:
                diagonal = A[i, i] - subtotal
                if diagonal <= 0:
                    raise ValueError("The matrix is not positive definite.")
                L[i, j] = np.sqrt(diagonal)
            else:
                L[i, j] = (A[i, j] - subtotal) / L[j, j]
    y, x = np.zeros(n), np.zeros(n)
    for i in range(n):
        y[i] = (b[i] - np.dot(L[i, :i], y[:i])) / L[i, i]
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - np.dot(L[i + 1:, i], x[i + 1:])) / L[i, i]
    return result(x, note="A = L @ L.T. Solve the two triangular systems using forward and backward substitution.",
                  metrics={"Residual ||Ax-b||∞": float(np.linalg.norm(A @ x - b, np.inf)),
                           "Factorization error": float(np.linalg.norm(A - L @ L.T))},
                  matrices={"Lower triangular L": L, "Transpose Lᵀ": L.T})
