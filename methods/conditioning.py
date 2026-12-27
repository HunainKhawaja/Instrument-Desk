"""Measure matrix sensitivity with the spectral (2-norm) condition number."""
import numpy as np
from .common import result, matrix


def solve(A):
    A = matrix(A, square=True)
    singular_values = np.linalg.svd(A, compute_uv=False)
    rank = int(np.linalg.matrix_rank(A))
    condition = float(np.linalg.cond(A, 2))
    note = "The 2-norm condition number is σ_max / σ_min. Large values mean greater sensitivity to input perturbations."
    if rank < len(A):
        note += " This matrix is numerically rank deficient; treat the condition estimate with caution."
    return result(condition, [{"Index": i + 1, "Singular value": v} for i, v in enumerate(singular_values)], note,
                  metrics={"Numerical rank": rank}, matrices={"Input A": A})
