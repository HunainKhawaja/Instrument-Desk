"""One closed Newton-Cotes panel with equally spaced nodes."""
from scipy.integrate import newton_cotes
from .common import result, interval


def solve(f, a, b, order=4):
    interval(a, b)
    if int(order) != order or not 1 <= order <= 8:
        raise ValueError("Choose a closed Newton-Cotes order from 1 to 8.")
    weights, _ = newton_cotes(order, equal=1)
    h = (b - a) / order
    total, rows = 0.0, []
    for i in range(order + 1):
        x = a + i * h
        value = f(x)
        total += h * weights[i] * value
        rows.append({"Node": i, "x": x, "f(x)": value, "Scaled weight": h * weights[i]})
    return result(float(total), rows, "Closed, single-panel rule. SciPy supplies the Newton-Cotes weights; the weighted sum is evaluated here.", metrics={"Nodes": order + 1})
