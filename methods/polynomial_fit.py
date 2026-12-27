"""Least-squares polynomial fit, with ascending-power coefficients."""
import numpy as np
from .common import result, points


def solve(x, y, degree=2, target=1.5):
    x, y = points(x, y)
    if int(degree) != degree or not 0 <= degree < len(x) or degree > 10:
        raise ValueError("Degree must be 0 to 10 and smaller than the number of points.")
    design = np.vander(x, N=degree + 1, increasing=True)
    coefficients, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank < degree + 1:
        raise ValueError("The polynomial fit is rank deficient. Lower its degree or rescale the data.")
    predicted = design @ coefficients
    grid = np.linspace(min(x[0], target), max(x[-1], target), 250)
    rows = [{"Power of x": i, "Coefficient": c} for i, c in enumerate(coefficients)]
    return result(float(np.polynomial.polynomial.polyval(target, coefficients)), rows,
                  "Coefficients are listed from the constant term upward. NumPy least squares solves the polynomial design matrix.",
                  metrics={"RMSE": float(np.sqrt(np.mean((predicted - y) ** 2)))},
                  plot_x=grid, plot_y=np.polynomial.polynomial.polyval(grid, coefficients), data_x=x, data_y=y)
