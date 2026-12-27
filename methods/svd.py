"""Reduced singular value decomposition with a rank-k approximation."""
import numpy as np
from scipy.linalg import svd
from .common import result, matrix


def solve(A, rank_k=1):
    A = matrix(A)
    if int(rank_k) != rank_k or not 1 <= rank_k <= min(A.shape):
        raise ValueError("Rank k must be between 1 and the smaller matrix dimension.")
    U, singular_values, Vt = svd(A, full_matrices=False)
    S = np.diag(singular_values)
    approximation = U[:, :rank_k] @ np.diag(singular_values[:rank_k]) @ Vt[:rank_k, :]
    rows = [{"Index": i + 1, "Singular value": value} for i, value in enumerate(singular_values)]
    return result(singular_values, rows, "SciPy computes A = U @ S @ Vᵀ. Keeping the largest k singular values gives a best rank-k approximation in the Frobenius and spectral norms.",
                  metrics={"Reconstruction error": float(np.linalg.norm(A - U @ S @ Vt)),
                           "Rank-k approximation error": float(np.linalg.norm(A - approximation))},
                  matrices={"U": U, "S": S, "Vᵀ": Vt, f"Rank-{rank_k} approximation": approximation})
