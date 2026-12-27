"""Doolittle LU with partial pivoting: P A = L U."""
import numpy as np
from .common import result, system, tiny_pivot


def solve(A, b):
    A, b = system(A, b)
    n = len(b)
    U, L, P = A.copy(), np.eye(n), np.eye(n)
    for k in range(n):
        pivot = k + int(np.argmax(np.abs(U[k:, k])))
        if tiny_pivot(U[pivot, k], A):
            raise ValueError("The matrix is singular or numerically rank deficient.")
        if pivot != k:
            U[[k, pivot]] = U[[pivot, k]]
            P[[k, pivot]] = P[[pivot, k]]
            L[[k, pivot], :k] = L[[pivot, k], :k]
        for i in range(k + 1, n):
            L[i, k] = U[i, k] / U[k, k]
            U[i, k:] -= L[i, k] * U[k, k:]
    pb = P @ b
    y, x = np.zeros(n), np.zeros(n)
    for i in range(n):
        y[i] = pb[i] - np.dot(L[i, :i], y[:i])
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - np.dot(U[i, i + 1:], x[i + 1:])) / U[i, i]
    return result(x, note="Convention: P @ A = L @ U. Solve L y = P b, then U x = y.",
                  metrics={"Residual ||Ax-b||∞": float(np.linalg.norm(A @ x - b, np.inf)),
                           "Factorization error": float(np.linalg.norm(P @ A - L @ U))},
                  matrices={"Permutation P": P, "Lower triangular L": L, "Upper triangular U": U})
