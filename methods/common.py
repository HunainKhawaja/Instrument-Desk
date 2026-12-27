"""Small validation and result helpers shared by the method files."""
import math
import numpy as np


def result(value, rows=None, note="", converged=True, metrics=None, **extra):
    return {"value": value, "rows": rows or [], "note": note,
            "converged": converged, "metrics": metrics or {}, **extra}


def iteration_settings(tolerance, max_iterations):
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Tolerance must be positive and finite.")
    if not 1 <= max_iterations <= 5000 or int(max_iterations) != max_iterations:
        raise ValueError("Maximum iterations must be an integer from 1 to 5000.")


def interval(a, b):
    if not math.isfinite(a) or not math.isfinite(b) or a >= b:
        raise ValueError("Use finite limits with a < b.")


def subdivisions(n):
    if int(n) != n or not 1 <= n <= 10000:
        raise ValueError("Subintervals must be an integer from 1 to 10000.")


def points(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or len(x) != len(y) or len(x) < 2:
        raise ValueError("Enter at least two x and y values, with matching lengths.")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("Data points must be finite.")
    if len(np.unique(x)) != len(x):
        raise ValueError("The x values must be distinct.")
    order = np.argsort(x)
    return x[order], y[order]


def matrix(A, square=False):
    A = np.array(A, dtype=float, copy=True)
    if A.ndim != 2 or min(A.shape) == 0 or max(A.shape) > 20 or not np.all(np.isfinite(A)):
        raise ValueError("Use a finite matrix of at most 20 by 20.")
    if square and A.shape[0] != A.shape[1]:
        raise ValueError("This method needs a square matrix.")
    return A


def system(A, b):
    A = matrix(A, square=True)
    b = np.array(b, dtype=float, copy=True)
    if b.ndim != 1 or len(b) != len(A) or not np.all(np.isfinite(b)):
        raise ValueError("The vector b must have one finite entry per matrix row.")
    return A, b


def tiny_pivot(value, A):
    scale = float(np.max(np.abs(A)))
    return abs(value) <= np.finfo(float).eps * max(A.shape) * scale


def finite_iterate(value):
    if not np.all(np.isfinite(value)) or np.max(np.abs(value)) > 1e150:
        raise ValueError("The iterations are diverging or overflowing. Try different starting values.")


def ode_inputs(x0, y0, end, h):
    if not all(math.isfinite(v) for v in (x0, y0, end, h)) or h <= 0 or end <= x0:
        raise ValueError("Use finite inputs, a positive step size, and an end x greater than initial x.")
    if math.ceil((end - x0) / h) > 10000:
        raise ValueError("Use a larger step size; at most 10000 steps are allowed.")
