"""Solve min ||Ax-b||₂; SciPy returns a minimum-norm least-squares solution."""
import numpy as np
from scipy.linalg import lstsq
from .common import result, matrix


def solve(A, b):
    A = matrix(A)
    b = np.asarray(b, dtype=float)
    if b.ndim != 1 or len(b) != len(A) or not np.all(np.isfinite(b)):
        raise ValueError("b must have one finite number for each row of A.")
    x, _, rank, singular_values = lstsq(A, b)
    residual = A @ x - b
    rows = [{"Row": i + 1, "b": b[i], "Ax": (A @ x)[i], "Residual": residual[i]} for i in range(len(b))]
    note = "SciPy lstsq computes the minimum-norm least-squares solution using an SVD-based solver."
    if rank < A.shape[1]:
        note += " The columns are rank deficient: the least-squares coefficients are not unique."
    return result(x, rows, note, metrics={"Residual ||Ax-b||₂": float(np.linalg.norm(residual)), "Rank": int(rank)},
                  matrices={"Design matrix A": A})
