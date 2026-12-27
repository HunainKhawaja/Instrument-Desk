"""Approximate a dominant real eigenpair using normalized power iteration."""
import numpy as np
from .common import result, matrix, iteration_settings


def solve(A, start, tolerance=1e-6, max_iterations=100):
    A = matrix(A, square=True)
    iteration_settings(tolerance, max_iterations)
    vector = np.asarray(start, dtype=float)
    if vector.ndim != 1 or len(vector) != len(A) or not np.all(np.isfinite(vector)) or np.linalg.norm(vector) == 0:
        raise ValueError("Enter a nonzero finite starting vector matching the matrix size.")
    vector = vector / np.linalg.norm(vector)
    rows = []
    for i in range(1, max_iterations + 1):
        next_vector = A @ vector
        length = np.linalg.norm(next_vector)
        if length == 0:
            raise ValueError("The starting vector maps to zero. Choose a different vector.")
        vector = next_vector / length
        eigenvalue = float(vector @ A @ vector)
        residual = float(np.linalg.norm(A @ vector - eigenvalue * vector))
        rows.append({"Iteration": i, "Eigenvalue": eigenvalue, "Residual": residual})
        if residual <= tolerance:
            return result(eigenvalue, rows, "The dominant-eigenvalue guarantee needs a unique largest magnitude and a starting vector with a component in its eigenvector direction.",
                          metrics={"Eigenpair residual": residual}, matrices={"Unit eigenvector": vector.reshape(-1, 1)})
    return result(eigenvalue, rows, "Iteration limit reached. Dominant magnitudes may be tied, or the dominant pair may be complex.", False,
                  {"Eigenpair residual": residual}, matrices={"Unit eigenvector": vector.reshape(-1, 1)})
