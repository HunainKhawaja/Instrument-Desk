"""Gauss-Legendre nodes on [-1,1], transformed to [a,b]."""
from numpy.polynomial.legendre import leggauss
from .common import result, interval


def solve(f, a, b, nodes=4):
    interval(a, b)
    if int(nodes) != nodes or not 1 <= nodes <= 20:
        raise ValueError("Choose 1 to 20 Gaussian nodes.")
    t, weights = leggauss(nodes)
    total, rows = 0.0, []
    for i in range(nodes):
        x = (a + b) / 2 + (b - a) * t[i] / 2
        weight = (b - a) * weights[i] / 2
        value = f(x)
        total += weight * value
        rows.append({"Node": i + 1, "x": x, "f(x)": value, "Scaled weight": weight})
    return result(float(total), rows, "NumPy supplies Legendre nodes and weights. n nodes integrate polynomials through degree 2n-1 exactly in exact arithmetic.", metrics={"Nodes": nodes})
