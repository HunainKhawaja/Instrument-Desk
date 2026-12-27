"""Reduced QR using the modified Gram-Schmidt routine."""
import numpy as np
from .gram_schmidt import factor
from .common import result, matrix


def solve(A):
    A = matrix(A)
    Q, R = factor(A)
    return result(Q, note="Reduced factorization A = Q @ R. Q has orthonormal columns; R is upper triangular. Uses modified Gram-Schmidt.",
                  metrics={"Reconstruction error": float(np.linalg.norm(A - Q @ R)),
                           "Orthogonality error": float(np.linalg.norm(Q.T @ Q - np.eye(Q.shape[1])))},
                  matrices={"Q": Q, "R": R})
