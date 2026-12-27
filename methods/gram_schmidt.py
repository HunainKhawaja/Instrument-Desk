"""Modified Gram-Schmidt orthonormalization of independent columns."""
import numpy as np
from .common import result, matrix


def factor(A):
    A = matrix(A)
    m, n = A.shape
    if m < n:
        raise ValueError("Use at least as many rows as columns.")
    Q, R = np.zeros((m, n)), np.zeros((n, n))
    threshold = np.finfo(float).eps * max(m, n) * np.linalg.norm(A)
    for j in range(n):
        vector = A[:, j].copy()
        for i in range(j):
            R[i, j] = np.dot(Q[:, i], vector)
            vector -= R[i, j] * Q[:, i]
        R[j, j] = np.linalg.norm(vector)
        if R[j, j] <= threshold:
            raise ValueError("Columns are dependent or too close to dependent for this method.")
        Q[:, j] = vector / R[j, j]
    return Q, R


def solve(A):
    Q, R = factor(A)
    return result(Q, note="Columns of Q form an orthonormal basis. This is modified Gram-Schmidt; finite precision can reduce orthogonality for ill-conditioned inputs.",
                  metrics={"Orthogonality error": float(np.linalg.norm(Q.T @ Q - np.eye(Q.shape[1])))},
                  matrices={"Orthonormal basis Q": Q, "Projection coefficients R": R})
