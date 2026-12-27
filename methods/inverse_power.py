"""Shifted inverse iteration: solve (A - shift I) w = v at every step."""
import numpy as np
from .common import result, matrix, iteration_settings


def solve(A, start, shift=0.0, tolerance=1e-6, max_iterations=100):
    A = matrix(A, square=True)
    iteration_settings(tolerance, max_iterations)
    vector = np.asarray(start, dtype=float)
    if vector.ndim != 1 or len(vector) != len(A) or not np.all(np.isfinite(vector)) or np.linalg.norm(vector) == 0:
        raise ValueError("Enter a nonzero finite starting vector matching the matrix size.")
    vector = vector / np.linalg.norm(vector)
    shifted = A - shift * np.eye(len(A))
    rows = []
    for i in range(1, max_iterations + 1):
        try:
            next_vector = np.linalg.solve(shifted, vector)
        except np.linalg.LinAlgError as exc:
            raise ValueError("A - shift*I is singular. Choose a different shift.") from exc
        vector = next_vector / np.linalg.norm(next_vector)
        eigenvalue = float(vector @ A @ vector)
        residual = float(np.linalg.norm(A @ vector - eigenvalue * vector))
        rows.append({"Iteration": i, "Eigenvalue": eigenvalue, "Residual": residual})
        if residual <= tolerance:
            return result(eigenvalue, rows, "Usually targets the eigenvalue closest to the shift. Requires suitable spectral separation and a suitable starting vector.",
                          metrics={"Eigenpair residual": residual}, matrices={"Unit eigenvector": vector.reshape(-1, 1)})
    return result(eigenvalue, rows, "Iteration limit reached; try another shift or starting vector.", False,
                  {"Eigenpair residual": residual}, matrices={"Unit eigenvector": vector.reshape(-1, 1)})
