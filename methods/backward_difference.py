"""First derivative from a backward difference."""
import math
from .common import result


def solve(f, x, h=0.001):
    if not math.isfinite(h) or h <= 0 or x - h == x:
        raise ValueError("Use a positive, finite step that changes x.")
    f0, f1 = f(x - h), f(x)
    value = (f1 - f0) / h
    return result(value, [{"x": x - h, "f(x)": f0}, {"x": x, "f(x)": f1}],
                  "First-order truncation error O(h) for a sufficiently smooth function. Very small h can amplify round-off.", metrics={"Step h": h})
