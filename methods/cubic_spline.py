"""Natural cubic spline: SciPy solves for the piecewise cubic coefficients."""
import numpy as np
from scipy.interpolate import CubicSpline
from .common import result, points


def solve(x, y, target):
    x, y = points(x, y)
    if target < x[0] or target > x[-1]:
        raise ValueError("Choose a target inside the data interval for spline interpolation.")
    spline = CubicSpline(x, y, bc_type="natural")
    rows = []
    for i in range(len(x) - 1):
        rows.append({"Left x": x[i], "Right x": x[i + 1],
                     "Cubic": spline.c[0, i], "Quadratic": spline.c[1, i],
                     "Linear": spline.c[2, i], "Constant": spline.c[3, i]})
    grid = np.linspace(x[0], x[-1], 250)
    return result(float(spline(target)), rows,
                  "Natural boundary conditions: endpoint second derivatives are zero. Each polynomial uses t = x - left endpoint. Implemented with scipy.interpolate.CubicSpline.",
                  plot_x=grid, plot_y=spline(grid), data_x=x, data_y=y)
